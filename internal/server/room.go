package server

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"math/big"
	mrand "math/rand/v2"
	"runtime/debug"
	"slices"
	"sync"
	"time"

	"github.com/rom/nomemory/internal/game"
)

// client is somebody with a token: a browser that controls one seat (online)
// or all human seats (everything else).
type client struct {
	token   string
	name    string
	seat    int                 // online: the seat; otherwise -1 = every human
	streams map[chan []byte]int // numbered, so the oldest can be found
	count   int                 // streams so far
	lost    time.Time           // when the last stream closed
}

// room is one game with its clock and its listeners.
type room struct {
	mu      sync.Mutex
	srv     *Server
	id      string // secret for local games, the four letter code for online ones
	online  bool
	open    bool // listed for everybody
	opt     game.Options
	clients []*client // clients[0] is the host
	bots    []string

	g         *game.Game
	round     int // counts games, so late timers and clients can tell them apart
	timer     *time.Timer
	timerSeq  int
	due       time.Time // when the timer fires
	paused    time.Time
	phase     string // the timed phase (peek or show) that phaseEnds belongs to
	phaseEnds time.Time
	started   time.Time
	pausedMS  time.Duration
	sprint    time.Time // deadline of a sprint
	turnEnds  time.Time
	claimed   map[int]bool // seats whose score was submitted
	seq       int
	touched   time.Time
	closed    bool
	over      bool // the result has been counted
}

var errGone = errors.New("the game is gone")

func token() string {
	var b [16]byte
	_, _ = rand.Read(b[:])
	return hex.EncodeToString(b[:])
}

const codeLetters = "ABCDEFGHJKLMNPRSTUVWXYZ"

func code() string {
	b := make([]byte, 4)
	for i := range b {
		n, _ := rand.Int(rand.Reader, big.NewInt(int64(len(codeLetters))))
		b[i] = codeLetters[n.Int64()]
	}
	return string(b)
}

func newRand() *mrand.Rand {
	var seed [32]byte
	_, _ = rand.Read(seed[:])
	return mrand.New(mrand.NewChaCha8(seed))
}

// --- what clients see -------------------------------------------------------

type seatView struct {
	game.Player
	Off bool `json:"off,omitempty"` // connection lost
}

type view struct {
	Seq     int          `json:"seq"`
	Room    string       `json:"room"`
	Online  bool         `json:"online"`
	Open    bool         `json:"open,omitempty"`
	You     int          `json:"you"` // seat, -1 = all humans, -2 = still in the lobby
	Host    bool         `json:"host"`
	Lobby   []lobbyView  `json:"lobby,omitempty"`
	Round   int          `json:"round"`
	Options game.Options `json:"options"`
	Game    *gameView    `json:"game,omitempty"`
	Events  []game.Event `json:"events,omitempty"`
	Emote   *emote       `json:"emote,omitempty"`
	Closed  bool         `json:"closed,omitempty"`
}

type lobbyView struct {
	Name string `json:"name"`
	Bot  string `json:"bot,omitempty"`
	Host bool   `json:"host,omitempty"`
	You  bool   `json:"you,omitempty"`
	Off  bool   `json:"off,omitempty"`
}

type emote struct {
	P int    `json:"p"`
	E string `json:"e"`
}

type gameView struct {
	Phase   string          `json:"phase"`
	Turn    int             `json:"turn"`
	Scene   string          `json:"scene"`
	Cards   []game.CardView `json:"cards"`
	Players []seatView      `json:"players"`
	Groups  int             `json:"groups"`
	Size    int             `json:"size"`
	Lives   int             `json:"lives"`
	Hints   int             `json:"hints"`
	Paused  bool            `json:"paused"`
	Elapsed int             `json:"elapsed"`            // ms
	Left    int             `json:"left,omitempty"`     // ms of a sprint
	TurnFor int             `json:"turnFor,omitempty"`  // ms left of the turn
	PhaseMS int             `json:"phaseFor,omitempty"` // ms left of the phase
	Result  *game.Result    `json:"result,omitempty"`
}

func ms(d time.Duration) int { return int(max(0, d) / time.Millisecond) }

func (r *room) elapsed(now time.Time) time.Duration {
	if r.g == nil {
		return 0
	}
	if !r.paused.IsZero() {
		now = r.paused
	}
	return now.Sub(r.started) - r.pausedMS
}

func (r *room) view(c *client, events []game.Event) view {
	now := time.Now()
	v := view{Seq: r.seq, Room: r.id, Online: r.online, Open: r.open, You: c.seat, Host: r.clients[0] == c, Round: r.round, Options: r.opt, Events: events, Closed: r.closed}
	if r.online {
		for i, q := range r.clients {
			v.Lobby = append(v.Lobby, lobbyView{Name: q.name, Host: i == 0, You: q == c, Off: len(q.streams) == 0})
		}
		for _, b := range r.bots {
			v.Lobby = append(v.Lobby, lobbyView{Bot: b})
		}
	}
	if g := r.g; g != nil {
		at := now
		if !r.paused.IsZero() {
			at = r.paused
		}
		gv := &gameView{Phase: g.Phase, Turn: g.Turn, Scene: g.Opt.Scene, Cards: g.Cards(), Groups: g.Groups, Size: g.Size, Lives: g.Lives, Hints: g.Hints, Paused: !r.paused.IsZero(), Elapsed: ms(r.elapsed(now))}
		if gv.Paused && g.Phase == game.PhasePeek { // no studying while the clock stands still
			for i := range gv.Cards {
				gv.Cards[i] = game.CardView{}
			}
		}
		if !r.sprint.IsZero() {
			gv.Left = ms(r.sprint.Sub(at))
		}
		if !r.turnEnds.IsZero() {
			gv.TurnFor = ms(r.turnEnds.Sub(at))
		}
		if g.Phase == game.PhasePeek || g.Phase == game.PhaseShow {
			gv.PhaseMS = ms(r.due.Sub(at))
		}
		for i, p := range g.Players {
			s := seatView{Player: p}
			if r.online && p.Bot == "" && !p.Left {
				s.Off = true
				for _, q := range r.clients {
					if q.seat == i && len(q.streams) > 0 {
						s.Off = false
					}
				}
			}
			gv.Players = append(gv.Players, s)
		}
		if g.Phase == game.PhaseOver {
			gv.Result = &g.Result
		}
		v.Game = gv
	}
	return v
}

// send gives every listener the new state; the lock is held.
func (r *room) send(e *emote) {
	r.seq++
	r.touched = time.Now()
	var events []game.Event
	if r.g != nil {
		events = r.g.Events()
	}
	for _, c := range r.clients {
		if len(c.streams) == 0 {
			continue
		}
		v := r.view(c, events)
		v.Emote = e
		b, err := json.Marshal(v)
		if err != nil {
			r.srv.log.Error("encode", "err", err)
			return
		}
		for ch := range c.streams {
			select {
			case ch <- b:
			default: // too slow: cut it off, the browser reconnects
				delete(c.streams, ch)
				close(ch)
			}
		}
	}
}

// --- the clock ----------------------------------------------------------------

// after replaces the timer; the lock is held.
func (r *room) after(d time.Duration, fn func()) {
	r.stop()
	seq := r.timerSeq
	r.due = time.Now().Add(d)
	r.timer = time.AfterFunc(d, func() {
		r.mu.Lock()
		defer r.mu.Unlock()
		if r.closed || r.timerSeq != seq {
			return
		}
		defer func() { // a bug in one game must not end all the others
			if e := recover(); e != nil {
				r.srv.log.Error("game crashed", "err", e, "stack", string(debug.Stack()))
				r.close()
			}
		}()
		r.timer = nil
		fn()
	})
}

func (r *room) stop() {
	r.timerSeq++
	if r.timer != nil {
		r.timer.Stop()
		r.timer = nil
	}
}

// schedule plans what happens next without anybody doing anything.
func (r *room) schedule() {
	r.stop()
	g := r.g
	if g == nil || !r.paused.IsZero() || r.closed {
		return
	}
	if r.online && !slices.ContainsFunc(r.clients, func(c *client) bool { return len(c.streams) > 0 }) {
		return // goes on when somebody is back
	}
	now := time.Now()
	wait := time.Duration(-1)
	var fn func()
	limit := func(d time.Duration, f func()) {
		if wait < 0 || d < wait {
			wait, fn = d, f
		}
	}
	if g.Phase != r.phase { // a reconnect or a pause does not start the time over
		r.phase = g.Phase
		switch g.Phase {
		case game.PhasePeek:
			r.phaseEnds = now.Add(g.PeekFor())
		case game.PhaseShow:
			r.phaseEnds = now.Add(time.Duration(g.Diff.Show) * time.Millisecond)
		}
	}
	switch g.Phase {
	case game.PhasePeek:
		limit(max(0, r.phaseEnds.Sub(now)), func() {
			g.EndPeek()
			r.startClock()
		})
	case game.PhaseShow:
		limit(max(0, r.phaseEnds.Sub(now)), func() { g.EndShow(); r.newTurn() })
	case game.PhasePlay:
		if think, ok := g.BotTurn(); ok {
			limit(time.Duration(think)*time.Millisecond, func() {
				turn := g.Turn
				if err := g.Flip(g.BotMove()); err != nil {
					g.Pass()
				}
				if g.Turn != turn {
					r.newTurn()
				}
			})
		} else if r.online {
			d := time.Duration(-1)
			if !r.turnEnds.IsZero() {
				d = max(0, r.turnEnds.Sub(now))
			}
			for _, c := range r.clients { // nobody waits long for a lost player
				if c.seat == g.Turn && len(c.streams) == 0 && !c.lost.IsZero() {
					if q := max(time.Second, 8*time.Second-now.Sub(c.lost)); d < 0 || q < d {
						d = q
					}
				}
			}
			if d >= 0 {
				limit(d, func() { g.Pass(); r.newTurn() })
			}
		}
	case game.PhaseOver:
		return
	}
	if !r.sprint.IsZero() {
		limit(max(0, r.sprint.Sub(now)), g.TimeUp)
	}
	if fn == nil {
		return
	}
	r.after(wait, func() { fn(); r.done() })
}

// startClock runs when the cards are ready to be played.
func (r *room) startClock() {
	g := r.g
	r.started, r.pausedMS = time.Now(), 0
	if g.Opt.Rules.Sprint && g.Phase == game.PhasePlay {
		r.sprint = r.started.Add(time.Duration(g.Diff.Time*g.Groups/g.Diff.Pairs) * time.Second)
	}
	r.newTurn()
}

func (r *room) newTurn() {
	r.turnEnds = time.Time{}
	if r.online && r.opt.TurnTime > 0 && r.g.Phase == game.PhasePlay && r.g.Players[r.g.Turn].Bot == "" {
		r.turnEnds = time.Now().Add(time.Duration(r.opt.TurnTime) * time.Second)
	}
}

// done finishes a change: the end of the game, the next timer, the news.
func (r *room) done() {
	g := r.g
	if g != nil && g.Phase == game.PhaseOver && !r.over {
		r.stop()
		g.Clock(r.elapsed(time.Now()).Seconds())
		if r.paused.IsZero() {
			r.paused = time.Now() // freezes the clock
		}
		r.over = true
	} else if g != nil && g.Phase != game.PhaseOver {
		r.schedule()
	}
	r.send(nil)
}

// --- actions --------------------------------------------------------------------

// start deals a new game; the lock is held.
func (r *room) start() error {
	o := r.opt
	o.Players = slices.Clone(r.opt.Players)
	if r.online {
		o.Players = nil
		if len(r.clients)+len(r.bots) < 2 {
			return errors.New("somebody is missing")
		}
		order := newRand().Perm(len(r.clients))
		for _, i := range order {
			r.clients[i].seat = len(o.Players)
			o.Players = append(o.Players, game.PlayerSpec{Name: r.clients[i].name})
		}
		for _, b := range r.bots {
			o.Players = append(o.Players, game.PlayerSpec{Bot: b})
		}
	}
	r.stop()
	st := r.srv.store
	st.mu.Lock()
	r.g = game.New(r.srv.catalog, o, &st.st.History, newRand())
	st.save()
	st.mu.Unlock()
	r.round++
	r.claimed = map[int]bool{}
	r.paused, r.sprint, r.over, r.phase = time.Time{}, time.Time{}, false, ""
	r.startClock()
	r.done()
	return nil
}

// checkPlayers makes sure a local game has the players its mode needs.
func checkPlayers(o game.Options) error {
	humans := 0
	for _, p := range o.Players {
		if p.Bot == "" {
			humans++
		}
	}
	if o.Mode == "online" || len(o.Players) == 0 || (humans == 0) != (o.Mode == "demo") {
		return errors.New("wrong players for this mode")
	}
	return nil
}

type action struct {
	Token   string        `json:"token"`
	Do      string        `json:"do"`
	Card    int           `json:"card"`
	Emote   string        `json:"emote"`
	Bot     string        `json:"bot"`
	Open    *bool         `json:"open"`
	Options *game.Options `json:"options"`
	Peek    *int          `json:"peek"` // again, start: the host's choice may have changed
}

// setPeek changes how long the cards are shown when a round starts.
func (r *room) setPeek(s *int) {
	if s != nil {
		r.opt.PeekTime = min(max(*s, 0), game.MaxPeekTime)
	}
}

var emotes = []string{"wave", "laugh", "wow", "think", "cry", "love", "sleep", "chicken"}

func (r *room) find(tok string) *client {
	for _, c := range r.clients {
		if c.token == tok {
			return c
		}
	}
	return nil
}

func (r *room) act(a action) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	if r.closed {
		return errGone
	}
	c := r.find(a.Token)
	if c == nil {
		return errGone
	}
	host := r.clients[0] == c
	mine := r.g != nil && (r.g.Turn == c.seat || c.seat == -1 && r.g.Players[r.g.Turn].Bot == "")
	idle := r.g == nil || r.g.Phase == game.PhaseOver
	switch a.Do {
	case "flip", "hint":
		if !mine || !r.paused.IsZero() || r.opt.Mode == "demo" {
			return game.ErrNotNow
		}
		turn := r.g.Turn
		var err error
		if a.Do == "flip" {
			err = r.g.Flip(a.Card)
		} else if r.online {
			err = game.ErrNoHints
		} else {
			err = r.g.Hint()
		}
		if err != nil {
			return err
		}
		if r.g.Turn != turn || r.g.Phase == game.PhasePlay && r.online {
			r.newTurn()
		}
		if r.g.Phase == game.PhaseShow {
			r.turnEnds = time.Time{}
		}
	case "skipshow": // an impatient player taps to hide a miss at once
		if !mine || r.g.Phase != game.PhaseShow || !r.paused.IsZero() {
			return game.ErrNotNow
		}
		r.g.EndShow()
		r.newTurn()
	case "skippeek":
		if r.online || r.g == nil || r.g.Phase != game.PhasePeek || !r.paused.IsZero() {
			return game.ErrNotNow
		}
		r.g.EndPeek()
		r.startClock()
	case "pause":
		if r.online || idle || !r.paused.IsZero() {
			return game.ErrNotNow
		}
		r.stop()
		r.paused = time.Now()
		r.send(nil)
		return nil
	case "resume":
		if r.online || idle || r.paused.IsZero() {
			return game.ErrNotNow
		}
		d := time.Since(r.paused)
		r.pausedMS += d
		r.phaseEnds = r.phaseEnds.Add(d)
		if !r.sprint.IsZero() {
			r.sprint = r.sprint.Add(d)
		}
		r.paused = time.Time{}
	case "again":
		if !host || !idle {
			return game.ErrNotNow
		}
		if a.Options != nil && !r.online {
			o := *a.Options
			if err := o.Normalize(r.srv.catalog); err != nil {
				return err
			}
			if err := checkPlayers(o); err != nil {
				return err
			}
			r.opt = o
		}
		r.setPeek(a.Peek)
		return r.start()
	case "start":
		if !host || !idle || !r.online {
			return game.ErrNotNow
		}
		r.setPeek(a.Peek)
		return r.start()
	case "lobby": // back to the lobby after an online game
		if !host || !idle || !r.online {
			return game.ErrNotNow
		}
		r.g = nil
		for _, q := range r.clients {
			q.seat = -2
		}
	case "options":
		if !host || !idle || !r.online || a.Options == nil {
			return game.ErrNotNow
		}
		o := *a.Options
		o.Mode, o.Players = "online", nil
		if err := o.Normalize(r.srv.catalog); err != nil {
			return err
		}
		r.opt = o
	case "open":
		if !host || !r.online || a.Open == nil {
			return game.ErrNotNow
		}
		r.open = *a.Open
	case "addbot":
		if !host || !idle || !r.online || len(r.clients)+len(r.bots) >= game.MaxPlayers {
			return game.ErrNotNow
		}
		if !slices.ContainsFunc(game.Bots, func(b game.Bot) bool { return b.ID == a.Bot }) {
			return errors.New("unknown opponent")
		}
		if slices.Contains(r.bots, a.Bot) {
			return game.ErrNotNow
		}
		r.bots = append(r.bots, a.Bot)
	case "dropbot":
		i := slices.Index(r.bots, a.Bot)
		if !host || !idle || !r.online || i < 0 {
			return game.ErrNotNow
		}
		r.bots = slices.Delete(r.bots, i, i+1)
	case "emote":
		if !slices.Contains(emotes, a.Emote) {
			return errors.New("unknown emote")
		}
		p := c.seat
		if p < 0 {
			p = slices.Index(r.clients, c)
		}
		r.send(&emote{P: p, E: a.Emote})
		return nil
	case "leave":
		r.leave(c)
		return nil
	default:
		return errors.New("unknown action")
	}
	r.done()
	return nil
}

// leave removes a client; the lock is held.
func (r *room) leave(c *client) {
	i := slices.Index(r.clients, c)
	for ch := range c.streams {
		close(ch)
	}
	c.streams = map[chan []byte]int{}
	if !r.online || len(r.clients) == 1 {
		r.close()
		return
	}
	r.clients = slices.Delete(r.clients, i, i+1)
	if r.g != nil && c.seat >= 0 {
		r.g.Leave(c.seat)
		if r.g.Phase != game.PhaseOver {
			r.newTurn()
		}
	}
	r.done()
}

func (r *room) close() {
	r.stop()
	r.closed = true
	r.send(nil)
	for _, c := range r.clients {
		for ch := range c.streams {
			close(ch)
		}
		c.streams = map[chan []byte]int{}
	}
	r.srv.forget(r.id)
}
