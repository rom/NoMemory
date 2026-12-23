package server

import (
	"bufio"
	"bytes"
	"encoding/json"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/rom/nomemory/internal/config"
	"github.com/rom/nomemory/internal/game"
)

type rig struct {
	t   *testing.T
	s   *Server
	url string
}

func start(t *testing.T, args ...string) *rig {
	t.Helper()
	cfg, err := config.Load(append([]string{"-data-dir", t.TempDir(), "-rate-limit", "0"}, args...), func(string) string { return "" }, io.Discard)
	if err != nil {
		t.Fatal(err)
	}
	s, err := New(cfg, os.DirFS("../../web"), slog.New(slog.NewTextHandler(io.Discard, nil)))
	if err != nil {
		t.Fatal(err)
	}
	h := httptest.NewServer(s.Handler())
	t.Cleanup(func() { s.Close(); h.Close() })
	return &rig{t, s, h.URL}
}

func (r *rig) post(path string, in, out any) int {
	r.t.Helper()
	b, _ := json.Marshal(in)
	res, err := http.Post(r.url+path, "application/json", bytes.NewReader(b))
	if err != nil {
		r.t.Fatal(err)
	}
	defer res.Body.Close()
	if out != nil {
		_ = json.NewDecoder(res.Body).Decode(out)
	}
	return res.StatusCode
}

type seat struct {
	r           *rig
	Room, Token string
	views       chan view
	last        view
}

func (r *rig) seat(path string, in any) *seat {
	r.t.Helper()
	p := &seat{r: r, views: make(chan view, 1000)}
	if c := r.post(path, in, p); c != 200 {
		r.t.Fatalf("%s: %d", path, c)
	}
	res, err := http.Get(r.url + "/api/rooms/" + p.Room + "/events?token=" + p.Token)
	if err != nil || res.StatusCode != 200 {
		r.t.Fatal("stream", err, res)
	}
	r.t.Cleanup(func() { res.Body.Close() })
	go func() {
		defer close(p.views)
		sc := bufio.NewScanner(res.Body)
		sc.Buffer(nil, 1<<20)
		for sc.Scan() {
			if b, ok := strings.CutPrefix(sc.Text(), "data: "); ok {
				var v view
				if json.Unmarshal([]byte(b), &v) == nil {
					p.views <- v
				}
			}
		}
	}()
	return p
}

// until waits for a state.
func (p *seat) until(what string, ok func(view) bool) view {
	p.r.t.Helper()
	if p.last.Seq > 0 && ok(p.last) {
		return p.last
	}
	limit := time.After(8 * time.Second)
	for {
		select {
		case v, open := <-p.views:
			if !open {
				p.r.t.Fatalf("stream ended waiting for %s", what)
			}
			p.last = v
			if ok(v) {
				return v
			}
		case <-limit:
			p.r.t.Fatalf("timeout waiting for %s", what)
		}
	}
}

func (p *seat) act(do string, more map[string]any) int {
	p.r.t.Helper()
	m := map[string]any{"token": p.Token, "do": do}
	for k, v := range more {
		m[k] = v
	}
	c := p.r.post("/api/rooms/"+p.Room+"/act", m, nil)
	return c
}

// clear plays a solo board knowing where everything is.
func (r *rig) clear(p *seat) view {
	rm := r.s.room(p.Room)
	groups := map[string][]int{}
	rm.mu.Lock()
	n := len(rm.g.Cards())
	rm.mu.Unlock()
	// learn by turning cards like anybody else
	p.act("skippeek", nil)
	for i := 0; i < n; i++ {
		v := p.until("a free table", func(v view) bool { return v.Game.Phase == game.PhasePlay || v.Game.Phase == game.PhaseOver })
		if v.Game.Phase == game.PhaseOver {
			return v
		}
		if v.Game.Cards[i].S != game.Down {
			continue
		}
		if c := p.act("flip", map[string]any{"card": i}); c != 204 {
			r.t.Fatalf("flip %d: %d", i, c)
		}
		seq := v.Seq
		v = p.until("the card", func(v view) bool { return v.Seq > seq })
		f := v.Game.Cards[i].F
		if f == nil {
			r.t.Fatal("turned card without a face")
		}
		groups[f.Pic] = append(groups[f.Pic], i)
		if v.Game.Phase == game.PhaseShow {
			p.act("skipshow", nil)
			seq = v.Seq
			p.until("cards down", func(v view) bool { return v.Seq > seq })
		}
	}
	for _, g := range groups {
		v := p.last
		if len(g) != 2 || v.Game.Cards[g[0]].S == game.Gone {
			continue
		}
		up := -1 // an odd card may still be face up
		for i, c := range v.Game.Cards {
			if c.S == game.Up {
				up = i
			}
		}
		if up >= 0 && up != g[0] && up != g[1] {
			p.act("flip", map[string]any{"card": g[0]})
			p.act("skipshow", nil)
			up = -1
		}
		for _, i := range g {
			if i != up {
				p.act("flip", map[string]any{"card": i})
			}
		}
		p.until("a match", func(v view) bool { return v.Game.Cards[g[0]].S == game.Gone })
	}
	return p.until("the end", func(v view) bool { return v.Game.Phase == game.PhaseOver })
}

func solo(name string) map[string]any {
	return map[string]any{"options": map[string]any{"mode": "solo", "difficulty": "supereasy", "preset": "classic", "players": []any{map[string]any{"name": name}}}}
}

func TestSoloGameToTopList(t *testing.T) {
	r := start(t)
	p := r.seat("/api/rooms", solo("Åsa"))
	v := p.until("the start", func(v view) bool { return v.Game != nil })
	if v.You != -1 || v.Game.Phase != game.PhasePeek || len(v.Game.Cards) != 12 {
		t.Fatalf("%+v", v)
	}
	v = r.clear(p)
	if !v.Game.Result.Won || v.Game.Players[0].Score <= 0 || v.Game.Result.Stars < 1 {
		t.Fatalf("%+v", v.Game.Result)
	}
	claim := map[string]any{"room": p.Room, "token": p.Token, "round": v.Round, "seat": 0, "name": "Åsa", "score": 999999}
	var got struct {
		Place, Score int
		Entries      []Score
	}
	if c := r.post("/api/scores", claim, &got); c != 200 || got.Place != 1 || got.Score != v.Game.Players[0].Score {
		t.Fatalf("%d %+v", c, got)
	}
	if c := r.post("/api/scores", claim, nil); c != 409 {
		t.Fatalf("score counted twice: %d", c)
	}
	res, _ := http.Get(r.url + "/api/scores?difficulty=all")
	b, _ := io.ReadAll(res.Body)
	if !strings.Contains(string(b), `"name":"Åsa"`) || !strings.Contains(string(b), `"difficulty":"supereasy"`) {
		t.Fatalf("%s", b)
	}
	// and it is on disk
	st, err := openStore(r.s.cfg.DataDir, 10, slog.Default())
	if err != nil || len(st.top("supereasy")) != 1 || st.st.History.Count != 1 {
		t.Fatal("not saved", err)
	}
	// play again with a different setup
	old := v.Game.Cards
	if c := p.act("again", nil); c != 204 {
		t.Fatal(c)
	}
	p.until("a new round", func(v view) bool { return v.Round == 2 })
	v = r.clear(p)
	same := true
	for i := range old {
		same = same && old[i].F.Pic == v.Game.Cards[i].F.Pic
	}
	if same {
		t.Fatal("the same cards again")
	}
}

func TestOnlineGame(t *testing.T) {
	r := start(t)
	a := r.seat("/api/rooms", map[string]any{"name": "Anna", "open": true, "options": map[string]any{"mode": "online", "difficulty": "hard", "preset": "polite"}})
	if len(a.Room) != 4 {
		t.Fatal(a.Room)
	}
	if c := a.act("start", nil); c != 409 {
		t.Fatal("started alone", c)
	}
	var list struct{ Rooms []map[string]any }
	res, _ := http.Get(r.url + "/api/rooms")
	_ = json.NewDecoder(res.Body).Decode(&list)
	if len(list.Rooms) != 1 || list.Rooms[0]["room"] != a.Room {
		t.Fatal(list)
	}
	b := r.seat("/api/rooms/"+strings.ToLower(a.Room)+"/join", map[string]any{"name": "Bo"})
	if c := b.act("start", nil); c != 409 {
		t.Fatal("a guest started the game")
	}
	a.until("both in the lobby", func(v view) bool { return len(v.Lobby) == 2 && !v.Lobby[1].Off })
	if c := a.act("addbot", map[string]any{"bot": "ella"}); c != 204 {
		t.Fatal(c)
	}
	if c := a.act("start", nil); c != 204 {
		t.Fatal(c)
	}
	va := a.until("the game", func(v view) bool { return v.Game != nil })
	vb := b.until("the game", func(v view) bool { return v.Game != nil })
	if va.You == vb.You || va.You < 0 || vb.You < 0 || len(va.Game.Players) != 3 {
		t.Fatal(va.You, vb.You)
	}
	if va.Game.TurnFor == 0 && va.Game.Players[va.Game.Turn].Bot == "" {
		t.Fatal("no turn clock")
	}
	if c := r.post("/api/rooms/"+a.Room+"/join", map[string]any{"name": "Late"}, nil); c != 409 {
		t.Fatal(c)
	}
	// only the player whose turn it is may move
	v := a.until("a human turn", func(v view) bool { return v.Game.Phase == game.PhasePlay && v.Game.Players[v.Game.Turn].Bot == "" })
	in, out := a, b
	if v.Game.Turn != va.You {
		in, out = b, a
	}
	free := 0
	for v.Game.Cards[free].S != game.Down {
		free++
	}
	if c := out.act("flip", map[string]any{"card": free}); c != 409 {
		t.Fatal("moved out of turn", c)
	}
	if c := in.act("flip", map[string]any{"card": free}); c != 204 {
		t.Fatal(c)
	}
	out.until("the card at the other side", func(v view) bool { return v.Game.Cards[free].S == game.Up && v.Game.Cards[free].F != nil })
	if c := in.act("emote", map[string]any{"emote": "wave"}); c != 204 {
		t.Fatal(c)
	}
	if c := in.act("pause", nil); c != 409 {
		t.Fatal("online games cannot be paused", c)
	}
	out.until("the emote", func(v view) bool { return v.Emote != nil && v.Emote.E == "wave" })
	if c := in.act("leave", nil); c != 204 {
		t.Fatal(c)
	}
	v = out.until("the farewell", func(v view) bool { return v.Game.Players[in.last.You].Left })
	if v.Game.Turn == in.last.You {
		t.Fatal("waiting for a player who left")
	}
}

func TestBotsDemoAndPause(t *testing.T) {
	r := start(t)
	p := r.seat("/api/rooms", map[string]any{"options": map[string]any{"mode": "demo", "difficulty": "superhard", "preset": "chaos", "series": "grownup", "players": []any{map[string]any{"bot": "ella"}, map[string]any{"bot": "goldie"}}}})
	p.until("the computer to move", func(v view) bool { return len(v.Events) > 0 && v.Events[0].T == "flip" })
	if c := p.act("flip", map[string]any{"card": 0}); c != 409 {
		t.Fatal("moved in the demo", c)
	}
	if c := p.act("pause", nil); c != 204 {
		t.Fatal(c)
	}
	v := p.until("the pause", func(v view) bool { return v.Game.Paused })
	select {
	case w := <-p.views:
		t.Fatalf("moved while paused: %+v", w.Events)
	case <-time.After(2300 * time.Millisecond):
	}
	if c := p.act("resume", nil); c != 204 {
		t.Fatal(c)
	}
	w := p.until("the game goes on", func(w view) bool { return w.Seq > v.Seq+1 })
	if w.Game.Elapsed > v.Game.Elapsed+2300 {
		t.Fatal("the clock ran while paused")
	}
}

func TestNothingLeaksThroughTheStream(t *testing.T) {
	r := start(t)
	p := r.seat("/api/rooms", map[string]any{"options": map[string]any{"mode": "solo", "difficulty": "insane", "preset": "words", "players": []any{map[string]any{"name": "x"}}}})
	v := p.until("the start", func(v view) bool { return v.Game != nil })
	b, _ := json.Marshal(v)
	if strings.Contains(string(b), `"pic"`) {
		t.Fatal("faces of hidden cards are sent")
	}
}

func TestGuardsAndFiles(t *testing.T) {
	r := start(t, "-rate-limit", "5", "-rate-burst", "6", "-trusted-proxies", "127.0.0.1/32", "-frame-ancestors", "'self' https://arcade.example")
	req := func(method, path, body string, h map[string]string) *http.Response {
		q, _ := http.NewRequest(method, r.url+path, strings.NewReader(body))
		for k, v := range h {
			q.Header.Set(k, v)
		}
		res, err := http.DefaultTransport.RoundTrip(q)
		if err != nil {
			t.Fatal(err)
		}
		_, _ = io.Copy(io.Discard, res.Body)
		res.Body.Close()
		return res
	}
	js := map[string]string{"Content-Type": "application/json", "X-Forwarded-For": "1.1.1.1"}
	if c := req("POST", "/api/rooms", "{}", map[string]string{"Content-Type": "text/plain"}).StatusCode; c != 415 {
		t.Error("simple cross-site form accepted", c)
	}
	if c := req("POST", "/api/rooms", "{}", map[string]string{"Content-Type": "application/json", "Sec-Fetch-Site": "cross-site"}).StatusCode; c != 403 {
		t.Error("cross-site", c)
	}
	if c := req("POST", "/api/rooms", `{"name":"`+strings.Repeat("x", 20000)+`"}`, js).StatusCode; c != 413 {
		t.Error("large body", c)
	}
	if c := req("POST", "/api/rooms", `{"options":{"mode":"solo"}}`, js).StatusCode; c != 400 {
		t.Error("game without players", c)
	}
	if c := req("GET", "/api/rooms/ABCD/events?token=x", "", nil).StatusCode; c != 410 {
		t.Error("unknown room", c)
	}
	limited := 0
	for range 12 {
		if req("GET", "/api/scores", "", map[string]string{"X-Forwarded-For": "2.2.2.2"}).StatusCode == 429 {
			limited++
		}
	}
	if limited < 3 || req("GET", "/api/scores", "", map[string]string{"X-Forwarded-For": "3.3.3.3"}).StatusCode != 200 {
		t.Error("rate limit is not per address", limited)
	}
	res := req("GET", "/", "", nil)
	if csp := res.Header.Get("Content-Security-Policy"); res.StatusCode != 200 || !strings.Contains(csp, "frame-ancestors 'self' https://arcade.example") {
		t.Error(res.StatusCode, csp)
	}
	res = req("GET", "/assets/cards.json", "", map[string]string{"Accept-Encoding": "gzip"})
	if res.Header.Get("Content-Encoding") != "gzip" {
		t.Error("not compressed")
	}
	if c := req("GET", "/assets/cards.json", "", map[string]string{"If-None-Match": res.Header.Get("Etag")}).StatusCode; c != 304 {
		t.Error("no 304", c)
	}
	for _, p := range []string{"/embed.go", "/assets/", "/nope"} {
		if c := req("GET", p, "", nil).StatusCode; c != 404 {
			t.Error(p, c)
		}
	}
}

func TestTopListPlacesAndDamage(t *testing.T) {
	dir := t.TempDir()
	log := slog.New(slog.NewTextHandler(io.Discard, nil))
	s, _ := openStore(dir, 3, log)
	for i, c := range []struct {
		pts   int
		d     string
		place int
	}{{100, "easy", 1}, {300, "easy", 1}, {200, "easy", 2}, {900, "hard", 1}, {50, "easy", 0}, {250, "easy", 2}} {
		if got := s.add(Score{Score: c.pts, Difficulty: c.d}); got != c.place {
			t.Errorf("%d: place %d, want %d", i, got, c.place)
		}
	}
	if e := s.top("easy"); len(e) != 3 || e[2].Score != 200 {
		t.Error(e)
	}
	if a := s.top("all"); len(a) != 3 || a[0].Score != 900 {
		t.Error(a)
	}
	if err := os.WriteFile(filepath.Join(dir, "nomemory.json"), []byte("{broken"), 0o600); err != nil {
		t.Fatal(err)
	}
	s, err := openStore(dir, 3, log)
	if err != nil || len(s.top("all")) != 0 {
		t.Fatal("damaged file", err)
	}
	if _, err := os.Stat(filepath.Join(dir, "nomemory.json.damaged")); err != nil {
		t.Error("the damaged file must be kept")
	}
}

func TestAgainNeedsTheSamePlayersAsANewGame(t *testing.T) {
	r := start(t)
	p := r.seat("/api/rooms", solo("A"))
	r.clear(p)
	for _, o := range []map[string]any{
		{"mode": "solo", "difficulty": "supereasy", "preset": "classic", "series": "kids", "players": []any{}},
		{"mode": "online", "difficulty": "supereasy", "preset": "classic", "series": "kids"},
		{"mode": "demo", "difficulty": "supereasy", "preset": "classic", "series": "kids", "players": []any{map[string]any{"name": "A"}}},
	} {
		if c := p.act("again", map[string]any{"options": o}); c != 409 {
			t.Fatalf("%v: %d", o, c)
		}
	}
	if c := p.act("again", solo("A")); c != 204 {
		t.Fatal(c)
	}
}

func TestPauseInThePeekHidesTheCardsAndKeepsTheTime(t *testing.T) {
	r := start(t)
	p := r.seat("/api/rooms", solo("A"))
	p.until("the peek", func(v view) bool { return v.Game.Phase == game.PhasePeek })
	time.Sleep(1200 * time.Millisecond)
	if c := p.act("pause", nil); c != 204 {
		t.Fatal(c)
	}
	v := p.until("the pause", func(v view) bool { return v.Game.Paused })
	for _, c := range v.Game.Cards {
		if c.F != nil {
			t.Fatal("cards can be studied while paused")
		}
	}
	time.Sleep(300 * time.Millisecond)
	if c := p.act("resume", nil); c != 204 {
		t.Fatal(c)
	}
	w := p.until("the peek again", func(w view) bool { return !w.Game.Paused })
	if w.Game.Cards[0].F == nil || w.Game.PhaseMS > v.Game.PhaseMS+50 || w.Game.PhaseMS < v.Game.PhaseMS-400 {
		t.Fatalf("time left %d, before %d", w.Game.PhaseMS, v.Game.PhaseMS)
	}
}

func TestLostPlayersDoNotSpin(t *testing.T) {
	past := time.Now().Add(-9 * time.Second)
	r := start(t)
	a := r.seat("/api/rooms", map[string]any{"name": "A", "options": map[string]any{"mode": "online", "difficulty": "hard", "preset": "polite", "series": "kids"}})
	a.until("the lobby", func(v view) bool { return v.Room != "" })
	b := r.seat("/api/rooms/"+a.last.Room+"/join", map[string]any{"name": "B"})
	a.until("two", func(v view) bool { return len(v.Lobby) == 2 })
	if c := a.act("start", nil); c != 204 {
		t.Fatal(c)
	}
	rm := r.s.room(a.last.Room)
	b.until("the start", func(v view) bool { return v.Game != nil })
	rm.mu.Lock()
	for _, c := range rm.clients {
		for ch := range c.streams {
			close(ch)
		}
		c.streams, c.lost = map[chan []byte]int{}, past
	}
	rm.schedule()
	seq := rm.seq
	rm.mu.Unlock()
	time.Sleep(300 * time.Millisecond)
	rm.mu.Lock()
	defer rm.mu.Unlock()
	if rm.seq-seq > 4 {
		t.Fatalf("%d changes with nobody there", rm.seq-seq)
	}
}

func TestALostSoloGameHasAResult(t *testing.T) {
	r := start(t)
	o := solo("A")
	o["options"].(map[string]any)["preset"] = "lives"
	p := r.seat("/api/rooms", o)
	p.until("the game", func(v view) bool { return v.Game != nil })
	rm := r.s.room(p.last.Room)
	rm.mu.Lock()
	rm.g.EndPeek()
	rm.g.TimeUp()
	rm.done()
	b, _ := json.Marshal(rm.view(rm.clients[0], nil))
	rm.mu.Unlock()
	if !strings.Contains(string(b), `"winners":[]`) {
		t.Fatal(string(b))
	}
}

func TestPeekTimeCanChangeBetweenRounds(t *testing.T) {
	r := start(t)
	o := solo("A")
	o["options"].(map[string]any)["peekTime"] = 20
	p := r.seat("/api/rooms", o)
	look := func(round, s int) {
		t.Helper()
		v := p.until("the look", func(v view) bool { return v.Round == round && v.Game.Phase == game.PhasePeek })
		if v.Game.PhaseMS < s*1000-500 || v.Game.PhaseMS > s*1000+1000 {
			t.Fatalf("round %d: %d ms left, want about %d s", round, v.Game.PhaseMS, s)
		}
	}
	look(1, 20)
	r.clear(p)
	if c := p.act("again", map[string]any{"peek": 30}); c != 204 {
		t.Fatal(c)
	}
	look(2, 30)
	r.clear(p)
	if c := p.act("again", map[string]any{"peek": 0}); c != 204 {
		t.Fatal(c)
	}
	look(3, 10)
}
