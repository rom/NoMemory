// Package server is the HTTP side of NoMemory: the client files, the JSON
// API, the event streams and the top list.
package server

import (
	"bytes"
	"compress/gzip"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log/slog"
	"mime"
	"net"
	"net/http"
	"net/netip"
	"path"
	"slices"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"github.com/rom/nomemory/internal/config"
	"github.com/rom/nomemory/internal/game"
)

// Version is set at build time.
var Version = "dev"

// Server holds all games.
type Server struct {
	cfg     *config.Config
	log     *slog.Logger
	catalog *game.Catalog
	store   *store
	files   fs.FS
	started time.Time
	meta    []byte
	csp     string

	mu      sync.Mutex
	rooms   map[string]*room
	streams atomic.Int64
	limits  *limiter
	gz      sync.Map // path -> *asset
	stop    context.CancelFunc
	ctx     context.Context
}

// New prepares the server; files is the web root.
func New(cfg *config.Config, files fs.FS, log *slog.Logger) (*Server, error) {
	b, err := fs.ReadFile(files, "assets/cards.json")
	if err != nil {
		return nil, err
	}
	cat, err := game.ParseCatalog(b)
	if err != nil {
		return nil, err
	}
	st, err := openStore(cfg.DataDir, cfg.ScoresKept, log)
	if err != nil {
		return nil, fmt.Errorf("data directory: %w", err)
	}
	s := &Server{cfg: cfg, log: log, catalog: cat, store: st, files: files, started: time.Now(), rooms: map[string]*room{}, limits: newLimiter(cfg.RateLimit, cfg.RateBurst)}
	s.csp = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; font-src 'self'; connect-src 'self' blob:; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors " + cfg.FrameAncestors
	s.meta, err = json.Marshal(map[string]any{
		"version": Version, "difficulties": game.Difficulties, "presets": game.Presets, "scenes": game.Scenes, "series": game.Series,
		"levels": game.Levels, "bots": game.Bots, "decks": cat.Decks, "cards": cat.Cards, "maxPlayers": game.MaxPlayers, "emotes": emotes,
		"online": cfg.Online, "demoAfter": cfg.DemoAfter, "kiosk": cfg.Kiosk, "scoresKept": cfg.ScoresKept,
		"defaults": map[string]string{"lang": cfg.Lang, "difficulty": cfg.Difficulty, "preset": cfg.Ruleset, "series": cfg.Series, "scene": cfg.Scene, "view": cfg.View, "theme": cfg.Theme},
	})
	if err != nil {
		return nil, err
	}
	s.ctx, s.stop = context.WithCancel(context.Background())
	go s.sweep()
	return s, nil
}

// Close ends all games and streams.
func (s *Server) Close() {
	s.stop()
	s.mu.Lock()
	rooms := make([]*room, 0, len(s.rooms))
	for _, r := range s.rooms {
		rooms = append(rooms, r)
	}
	s.mu.Unlock()
	for _, r := range rooms {
		r.mu.Lock()
		if !r.closed {
			r.close()
		}
		r.mu.Unlock()
	}
}

// Handler returns the complete HTTP handler.
func (s *Server) Handler() http.Handler {
	api := http.NewServeMux()
	api.HandleFunc("GET /api/meta", func(w http.ResponseWriter, _ *http.Request) { raw(w, s.meta) })
	api.HandleFunc("GET /api/scores", s.getScores)
	api.HandleFunc("POST /api/scores", s.postScore)
	api.HandleFunc("GET /api/rooms", s.listRooms)
	api.HandleFunc("POST /api/rooms", s.createRoom)
	api.HandleFunc("POST /api/rooms/{id}/join", s.joinRoom)
	api.HandleFunc("POST /api/rooms/{id}/act", s.act)
	api.HandleFunc("GET /api/rooms/{id}/events", s.stream)
	api.HandleFunc("/api/", func(w http.ResponseWriter, _ *http.Request) { fail(w, http.StatusNotFound, "not found") })

	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		s.mu.Lock()
		n := len(s.rooms)
		s.mu.Unlock()
		reply(w, map[string]any{"status": "ok", "version": Version, "games": n, "uptime": int(time.Since(s.started).Seconds())})
	})
	mux.Handle("/api/", s.guard(api))
	mux.HandleFunc("/", s.static)
	return s.headers(mux)
}

func (s *Server) headers(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		h := w.Header()
		h.Set("Content-Security-Policy", s.csp)
		h.Set("X-Content-Type-Options", "nosniff")
		h.Set("Referrer-Policy", "same-origin")
		h.Set("Cross-Origin-Opener-Policy", "same-origin")
		h.Set("Cross-Origin-Resource-Policy", "same-origin")
		h.Set("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
		if s.cfg.HSTS && r.TLS != nil {
			h.Set("Strict-Transport-Security", "max-age=31536000")
		}
		defer func() {
			if e := recover(); e != nil {
				if e == http.ErrAbortHandler {
					panic(e)
				}
				s.log.Error("panic", "path", r.URL.Path, "err", e)
				w.WriteHeader(http.StatusInternalServerError)
			}
		}()
		next.ServeHTTP(w, r)
	})
}

// guard protects the API: rate limit, no cross-site requests, small bodies.
func (s *Server) guard(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if !s.limits.allow(s.clientIP(r)) {
			w.Header().Set("Retry-After", "2")
			fail(w, http.StatusTooManyRequests, "slow down")
			return
		}
		if r.Method == http.MethodPost {
			if site := r.Header.Get("Sec-Fetch-Site"); site == "cross-site" || site == "same-site" {
				fail(w, http.StatusForbidden, "cross-site request")
				return
			}
			if ct, _, _ := mime.ParseMediaType(r.Header.Get("Content-Type")); ct != "application/json" {
				fail(w, http.StatusUnsupportedMediaType, "send JSON")
				return
			}
			r.Body = http.MaxBytesReader(w, r.Body, 16<<10)
		}
		w.Header().Set("Cache-Control", "no-store")
		next.ServeHTTP(w, r)
	})
}

// clientIP believes X-Forwarded-For only from trusted proxies.
func (s *Server) clientIP(r *http.Request) netip.Addr {
	host, _, _ := net.SplitHostPort(r.RemoteAddr)
	ip, _ := netip.ParseAddr(host)
	ip = ip.Unmap()
	trusted := func(a netip.Addr) bool {
		for _, p := range s.cfg.Proxies {
			if p.Contains(a) {
				return true
			}
		}
		return false
	}
	hops := strings.Split(strings.Join(r.Header.Values("X-Forwarded-For"), ","), ",")
	for i := len(hops) - 1; i >= 0 && trusted(ip); i-- {
		a, err := netip.ParseAddr(strings.TrimSpace(hops[i]))
		if err != nil {
			break
		}
		ip = a.Unmap()
	}
	return ip
}

func raw(w http.ResponseWriter, b []byte) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_, _ = w.Write(b)
}

func reply(w http.ResponseWriter, v any) {
	b, err := json.Marshal(v)
	if err != nil {
		fail(w, http.StatusInternalServerError, "encode")
		return
	}
	raw(w, b)
}

func fail(w http.ResponseWriter, code int, msg string) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(code)
	b, _ := json.Marshal(map[string]string{"error": msg})
	_, _ = w.Write(b)
}

func read(w http.ResponseWriter, r *http.Request, v any) bool {
	if err := json.NewDecoder(r.Body).Decode(v); err != nil {
		var big *http.MaxBytesError
		if errors.As(err, &big) {
			fail(w, http.StatusRequestEntityTooLarge, "too much")
		} else {
			fail(w, http.StatusBadRequest, "bad JSON")
		}
		return false
	}
	return true
}

// --- rooms --------------------------------------------------------------------

func (s *Server) room(id string) *room {
	s.mu.Lock()
	defer s.mu.Unlock()
	if len(id) == 4 {
		id = strings.ToUpper(id)
	}
	return s.rooms[id]
}

func (s *Server) forget(id string) {
	s.mu.Lock()
	delete(s.rooms, id)
	s.mu.Unlock()
}

func (s *Server) createRoom(w http.ResponseWriter, r *http.Request) {
	var in struct {
		Options game.Options `json:"options"`
		Name    string       `json:"name"`
		Open    bool         `json:"open"`
	}
	if !read(w, r, &in) {
		return
	}
	o := in.Options
	online := o.Mode == "online"
	if online && !s.cfg.Online {
		fail(w, http.StatusForbidden, "online games are turned off")
		return
	}
	if online {
		o.Players = nil
		if o.TurnTime == 0 {
			o.TurnTime = s.cfg.TurnTime
		}
	}
	if err := o.Normalize(s.catalog); err != nil {
		fail(w, http.StatusBadRequest, err.Error())
		return
	}
	if !online {
		if err := checkPlayers(o); err != nil {
			fail(w, http.StatusBadRequest, err.Error())
			return
		}
	}
	c := &client{token: token(), name: game.CleanName(in.Name), seat: -1, streams: map[chan []byte]int{}, lost: time.Now()}
	rm := &room{srv: s, online: online, open: online && in.Open, opt: o, clients: []*client{c}, touched: time.Now()}
	if online {
		c.seat = -2
	}
	s.mu.Lock()
	if len(s.rooms) >= s.cfg.MaxRooms {
		s.mu.Unlock()
		fail(w, http.StatusServiceUnavailable, "too many games right now")
		return
	}
	for rm.id == "" || s.rooms[rm.id] != nil {
		if online {
			rm.id = code()
		} else {
			rm.id = token()
		}
	}
	s.rooms[rm.id] = rm
	s.mu.Unlock()
	if !online {
		rm.mu.Lock()
		err := rm.start()
		rm.mu.Unlock()
		if err != nil {
			s.forget(rm.id)
			fail(w, http.StatusBadRequest, err.Error())
			return
		}
	}
	s.log.Debug("game created", "mode", o.Mode, "difficulty", o.Difficulty, "ruleset", o.Preset)
	reply(w, map[string]string{"room": rm.id, "token": c.token})
}

func (s *Server) joinRoom(w http.ResponseWriter, r *http.Request) {
	var in struct {
		Name string `json:"name"`
	}
	if !read(w, r, &in) {
		return
	}
	rm := s.room(r.PathValue("id"))
	if rm == nil || !rm.online {
		fail(w, http.StatusNotFound, "no such game")
		return
	}
	rm.mu.Lock()
	defer rm.mu.Unlock()
	switch {
	case rm.closed:
		fail(w, http.StatusNotFound, "no such game")
	case rm.g != nil:
		fail(w, http.StatusConflict, "already started")
	case len(rm.clients)+len(rm.bots) >= game.MaxPlayers:
		fail(w, http.StatusConflict, "full")
	default:
		c := &client{token: token(), name: game.CleanName(in.Name), seat: -2, streams: map[chan []byte]int{}, lost: time.Now()}
		rm.clients = append(rm.clients, c)
		rm.send(nil)
		reply(w, map[string]string{"room": rm.id, "token": c.token})
	}
}

func (s *Server) listRooms(w http.ResponseWriter, _ *http.Request) {
	type item struct {
		Room       string `json:"room"`
		Host       string `json:"host"`
		Players    int    `json:"players"`
		Difficulty string `json:"difficulty"`
		Preset     string `json:"preset"`
		Series     string `json:"series"`
	}
	out := []item{}
	s.mu.Lock()
	var rooms []*room
	for _, rm := range s.rooms {
		if rm.online {
			rooms = append(rooms, rm)
		}
	}
	s.mu.Unlock()
	for _, rm := range rooms {
		rm.mu.Lock()
		if n := len(rm.clients) + len(rm.bots); rm.open && !rm.closed && rm.g == nil && n < game.MaxPlayers && len(out) < 50 {
			out = append(out, item{rm.id, rm.clients[0].name, n, rm.opt.Difficulty, rm.opt.Preset, rm.opt.Series})
		}
		rm.mu.Unlock()
	}
	reply(w, map[string]any{"rooms": out})
}

func (s *Server) act(w http.ResponseWriter, r *http.Request) {
	var a action
	if !read(w, r, &a) {
		return
	}
	rm := s.room(r.PathValue("id"))
	if rm == nil {
		fail(w, http.StatusGone, errGone.Error())
		return
	}
	switch err := rm.act(a); {
	case err == nil:
		w.WriteHeader(http.StatusNoContent)
	case errors.Is(err, errGone):
		fail(w, http.StatusGone, err.Error())
	default:
		fail(w, http.StatusConflict, err.Error())
	}
}

// stream sends the state of a game as server-sent events.
func (s *Server) stream(w http.ResponseWriter, r *http.Request) {
	rm := s.room(r.PathValue("id"))
	if rm == nil {
		fail(w, http.StatusGone, errGone.Error())
		return
	}
	if s.streams.Add(1) > int64(s.cfg.MaxStreams) {
		s.streams.Add(-1)
		fail(w, http.StatusServiceUnavailable, "too many players right now")
		return
	}
	defer s.streams.Add(-1)
	ch := make(chan []byte, 64)
	rm.mu.Lock()
	c := rm.find(r.URL.Query().Get("token"))
	if c == nil || rm.closed {
		rm.mu.Unlock()
		fail(w, http.StatusGone, errGone.Error())
		return
	}
	wasOff := len(c.streams) == 0
	if len(c.streams) >= 4 { // most likely left over from a network that is gone
		var old chan []byte
		for o, n := range c.streams {
			if old == nil || n < c.streams[old] {
				old = o
			}
		}
		delete(c.streams, old)
		close(old)
	}
	c.count++
	c.streams[ch] = c.count
	first, _ := json.Marshal(rm.view(c, nil))
	if wasOff && rm.online {
		if rm.g != nil && rm.g.Phase != game.PhaseOver {
			rm.schedule()
		}
		rm.send(nil)
	}
	rm.mu.Unlock()
	defer func() {
		rm.mu.Lock()
		delete(c.streams, ch)
		if len(c.streams) == 0 && !rm.closed && slices.Contains(rm.clients, c) {
			c.lost = time.Now()
			if rm.online {
				if rm.g != nil && rm.g.Phase != game.PhaseOver {
					rm.schedule()
				}
				rm.send(nil)
			}
		}
		rm.mu.Unlock()
	}()

	h := w.Header()
	h.Set("Content-Type", "text/event-stream")
	h.Set("X-Accel-Buffering", "no")
	rc := http.NewResponseController(w)
	_ = rc.SetReadDeadline(time.Time{}) // the stream outlives the server's read timeout
	write := func(b []byte) bool {
		_ = rc.SetWriteDeadline(time.Now().Add(20 * time.Second))
		if _, err := fmt.Fprintf(w, "data: %s\n\n", b); err != nil {
			return false
		}
		return rc.Flush() == nil
	}
	if !write(first) {
		return
	}
	beat := time.NewTicker(15 * time.Second)
	defer beat.Stop()
	for {
		select {
		case b, ok := <-ch:
			if !ok || !write(b) {
				return
			}
		case <-beat.C:
			_ = rc.SetWriteDeadline(time.Now().Add(20 * time.Second))
			if _, err := io.WriteString(w, ": beat\n\n"); err != nil || rc.Flush() != nil {
				return
			}
		case <-r.Context().Done():
			return
		case <-s.ctx.Done():
			return
		}
	}
}

// sweep forgets abandoned games.
func (s *Server) sweep() {
	t := time.NewTicker(20 * time.Second)
	defer t.Stop()
	for {
		select {
		case <-s.ctx.Done():
			return
		case <-t.C:
		}
		s.limits.clean()
		s.mu.Lock()
		rooms := make([]*room, 0, len(s.rooms))
		for _, r := range s.rooms {
			rooms = append(rooms, r)
		}
		s.mu.Unlock()
		for _, r := range rooms {
			r.mu.Lock()
			if !r.closed {
				last := time.Time{}
				here := false
				for _, c := range r.clients {
					here = here || len(c.streams) > 0
					if c.lost.After(last) {
						last = c.lost
					}
				}
				if time.Since(r.touched) > s.cfg.RoomIdle || !here && time.Since(last) > 5*time.Minute {
					r.close()
				} else if here && r.online { // who is gone for good must not keep the others waiting
					for _, c := range slices.Clone(r.clients) {
						if len(c.streams) == 0 && time.Since(c.lost) > 2*time.Minute {
							r.leave(c)
						}
					}
				}
			}
			r.mu.Unlock()
		}
	}
}

// --- top list -------------------------------------------------------------------

func (s *Server) getScores(w http.ResponseWriter, r *http.Request) {
	d := r.URL.Query().Get("difficulty")
	if d == "" {
		d = "all"
	}
	reply(w, map[string]any{"entries": s.store.top(d)})
}

// postScore puts a finished game on the top list. The result comes from the
// server's own game, never from the request.
func (s *Server) postScore(w http.ResponseWriter, r *http.Request) {
	var in struct {
		Room  string `json:"room"`
		Token string `json:"token"`
		Round int    `json:"round"`
		Seat  int    `json:"seat"`
		Name  string `json:"name"`
		Score int    `json:"score"` // informative, for launchers that listen in
	}
	if !read(w, r, &in) {
		return
	}
	rm := s.room(in.Room)
	if rm == nil {
		fail(w, http.StatusGone, errGone.Error())
		return
	}
	rm.mu.Lock()
	c := rm.find(in.Token)
	g := rm.g
	if c == nil || g == nil || g.Phase != game.PhaseOver || rm.round != in.Round || in.Seat < 0 || in.Seat >= len(g.Players) ||
		g.Players[in.Seat].Bot != "" || c.seat != -1 && c.seat != in.Seat || rm.claimed[in.Seat] {
		rm.mu.Unlock()
		fail(w, http.StatusConflict, "no result to save")
		return
	}
	rm.claimed[in.Seat] = true
	p := g.Players[in.Seat]
	name := game.CleanName(in.Name)
	if name == "" {
		name = p.Name
	}
	if name == "" {
		name = "???"
	}
	e := Score{Name: name, Score: p.Score, Date: time.Now().UTC().Truncate(time.Second), Difficulty: g.Opt.Difficulty, Preset: g.Opt.Preset, Series: g.Opt.Series, Mode: g.Opt.Mode, Misses: p.Misses, Seconds: int(rm.elapsed(time.Now()).Seconds())}
	rm.mu.Unlock()
	place := 0
	if e.Score > 0 {
		place = s.store.add(e)
	}
	reply(w, map[string]any{"place": place, "score": e.Score, "entries": s.store.top(e.Difficulty)})
}

// --- files ------------------------------------------------------------------------

type asset struct {
	body, gz []byte
	etag     string
	ctype    string
}

func (s *Server) load(name string) (*asset, error) {
	live := s.cfg.WebDir != ""
	if !live {
		if a, ok := s.gz.Load(name); ok {
			return a.(*asset), nil
		}
	}
	b, err := fs.ReadFile(s.files, name)
	if err != nil {
		return nil, err
	}
	a := &asset{body: b, ctype: mime.TypeByExtension(path.Ext(name))}
	switch path.Ext(name) { // do not depend on the system's tables
	case ".js":
		a.ctype = "text/javascript; charset=utf-8"
	case ".css":
		a.ctype = "text/css; charset=utf-8"
	case ".html":
		a.ctype = "text/html; charset=utf-8"
	case ".json":
		a.ctype = "application/json; charset=utf-8"
	case ".webmanifest":
		a.ctype = "application/manifest+json"
	case ".webp":
		a.ctype = "image/webp"
	case ".glb":
		a.ctype = "model/gltf-binary"
	case ".webm":
		a.ctype = "video/webm"
	case ".mp4":
		a.ctype = "video/mp4"
	}
	h := uint64(14695981039346656037)
	for _, c := range b {
		h = (h ^ uint64(c)) * 1099511628211
	}
	a.etag = `"` + strconv.FormatUint(h, 36) + `"`
	switch path.Ext(name) {
	case ".js", ".css", ".html", ".json", ".glb", ".svg", ".webmanifest":
		var buf bytes.Buffer
		z, _ := gzip.NewWriterLevel(&buf, gzip.BestCompression)
		_, _ = z.Write(b)
		_ = z.Close()
		if buf.Len() < len(b)*9/10 {
			a.gz = buf.Bytes()
		}
	}
	if a.gz == nil {
		a.body = nil // pictures and films are read from the binary when needed
	}
	if !live {
		s.gz.Store(name, a)
	}
	return a, nil
}

func (s *Server) static(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet && r.Method != http.MethodHead {
		w.Header().Set("Allow", "GET, HEAD")
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
		return
	}
	name := strings.TrimPrefix(path.Clean(r.URL.Path), "/")
	if name == "" || name == "." {
		name = "index.html"
	}
	if !fs.ValidPath(name) || strings.HasSuffix(name, ".go") {
		http.NotFound(w, r)
		return
	}
	a, err := s.load(name)
	if err != nil {
		http.NotFound(w, r)
		return
	}
	h := w.Header()
	h.Set("Content-Type", a.ctype)
	h.Set("Etag", a.etag)
	h.Set("Cache-Control", "no-cache") // always ask, answered with 304
	if strings.HasPrefix(name, "assets/") {
		h.Set("Cache-Control", "public, max-age=86400")
	}
	if a.gz == nil {
		f, err := s.files.Open(name)
		if err != nil {
			http.NotFound(w, r)
			return
		}
		defer f.Close()
		if rs, ok := f.(io.ReadSeeker); ok {
			http.ServeContent(w, r, "", time.Time{}, rs)
		}
		return
	}
	body := a.body
	h.Set("Vary", "Accept-Encoding")
	if strings.Contains(r.Header.Get("Accept-Encoding"), "gzip") && r.Header.Get("Range") == "" {
		h.Set("Content-Encoding", "gzip")
		body = a.gz
	}
	http.ServeContent(w, r, "", time.Time{}, bytes.NewReader(body))
}

// --- rate limit ----------------------------------------------------------------------

type bucket struct {
	n    float64
	last time.Time
}

type limiter struct {
	mu    sync.Mutex
	rate  float64
	burst float64
	m     map[netip.Addr]*bucket
}

func newLimiter(rate float64, burst int) *limiter {
	return &limiter{rate: rate, burst: float64(max(1, burst)), m: map[netip.Addr]*bucket{}}
}

func (l *limiter) allow(ip netip.Addr) bool {
	if l.rate <= 0 {
		return true
	}
	if ip.Is6() { // one household, one budget
		p, _ := ip.Prefix(64)
		ip = p.Addr()
	}
	l.mu.Lock()
	defer l.mu.Unlock()
	now := time.Now()
	b := l.m[ip]
	if b == nil {
		if len(l.m) > 100000 {
			return false
		}
		b = &bucket{n: l.burst, last: now}
		l.m[ip] = b
	}
	b.n = min(l.burst, b.n+now.Sub(b.last).Seconds()*l.rate)
	b.last = now
	if b.n < 1 {
		return false
	}
	b.n--
	return true
}

func (l *limiter) clean() {
	l.mu.Lock()
	defer l.mu.Unlock()
	for k, b := range l.m {
		if time.Since(b.last) > time.Minute {
			delete(l.m, k)
		}
	}
}
