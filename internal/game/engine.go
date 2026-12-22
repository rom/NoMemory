package game

import (
	"errors"
	"math/rand/v2"
	"slices"
)

// Face is what is printed on a card.
type Face struct {
	Pic    string `json:"pic,omitempty"`
	Word   bool   `json:"word,omitempty"`   // the name instead of the picture
	Tint   int    `json:"tint,omitempty"`   // 1 = the odd colouring ("twins")
	Action string `json:"action,omitempty"` // chaos cards
}

type card struct {
	face  Face
	group int
	up    bool
	gone  bool
	seen  bool // has been face up
}

// Card states sent to clients.
const (
	Down = iota
	Up
	Gone
)

// CardView is the public side of a card; the face is only set when visible.
type CardView struct {
	S int   `json:"s"`
	F *Face `json:"f,omitempty"`
}

// Phases of a game.
const (
	PhasePeek = "peek" // all cards shown at the start
	PhasePlay = "play"
	PhaseShow = "show" // a miss is on display
	PhaseOver = "over"
)

// Player is a seat with its result.
type Player struct {
	Name   string `json:"name"`
	Bot    string `json:"bot,omitempty"`
	Score  int    `json:"score"`
	Pairs  int    `json:"pairs"`
	Misses int    `json:"misses"`
	Moves  int    `json:"moves"`
	Streak int    `json:"streak"`
	Best   int    `json:"best"` // longest streak
	Skip   bool   `json:"skip,omitempty"`
	Left   bool   `json:"left,omitempty"`

	won []string // pictures taken, for "steal"
}

// Event tells the clients what just happened, for animation and sound.
type Event struct {
	T     string   `json:"t"`
	P     int      `json:"p"`
	Cards []int    `json:"c,omitempty"`
	Faces []Face   `json:"f,omitempty"`
	Pic   string   `json:"pic,omitempty"`
	N     int      `json:"n,omitempty"`
	To    int      `json:"to,omitempty"`
	Act   string   `json:"act,omitempty"`
	Swaps [][2]int `json:"swaps,omitempty"`
}

// Actions on chaos cards.
var Actions = []string{"bonus", "peek", "swap", "steal", "skip", "again"}

// Game is one round of memory.
type Game struct {
	Opt     Options
	Diff    Difficulty
	Players []Player
	Turn    int
	Phase   string
	Round   int
	Lives   int // left, -1 = no limit
	Hints   int
	Size    int // cards in a group
	Groups  int
	Result  Result

	cards  []card
	open   []int // cards face up this turn
	misses int
	rng    *rand.Rand
	brains map[int]*brain
	events []Event
}

// Result is set when the game is over.
type Result struct {
	Winners []int  `json:"winners"` // seats, several when tied
	Won     bool   `json:"won"`     // solo: cleared; otherwise a human won
	Reason  string `json:"reason"`  // clear, lives, time, left
	Stars   int    `json:"stars"`   // campaign and solo
	Bonus   int    `json:"bonus"`   // time bonus included in the score
}

// Errors returned for moves that are not allowed.
var (
	ErrNotNow  = errors.New("not now")
	ErrBadCard = errors.New("that card cannot be turned")
	ErrNoHints = errors.New("no hints left")
)

// New deals a game. The options must be normalized.
func New(cat *Catalog, o Options, h *History, rng *rand.Rand) *Game {
	d := FindDifficulty(o.Difficulty)
	g := &Game{Opt: o, Diff: d, Phase: PhasePlay, Lives: -1, Hints: d.Hints, Size: 2, Groups: d.Pairs, rng: rng, brains: map[int]*brain{}}
	if g.Opt.Scene == "" {
		g.Opt.Scene = Scenes[rng.IntN(len(Scenes))]
	}
	if o.Mode == "campaign" {
		l, _ := LevelAt(o.Level)
		g.Groups = l.Pairs
	}
	if o.Rules.Match == "triplets" {
		g.Size = 3
		g.Groups = max(4, g.Groups*2/3)
	}
	if o.Rules.Lives {
		g.Lives = max(4, d.Lives*g.Groups/d.Pairs)
	}
	for i, p := range o.Players {
		g.Players = append(g.Players, Player{Name: p.Name, Bot: p.Bot})
		if p.Bot != "" {
			g.brains[i] = newBrain(p.Bot, rng)
		}
	}
	g.deal(cat, h)
	if len(g.Players) > 1 && o.Mode != "campaign" {
		g.Turn = rng.IntN(len(g.Players))
	}
	if o.Rules.Peek && d.Peek > 0 {
		g.Phase = PhasePeek
		g.emit(Event{T: "peek"})
	} else {
		g.emit(Event{T: "turn", P: g.Turn})
	}
	return g
}

func (g *Game) deal(cat *Catalog, h *History) {
	n := g.Groups
	twins := g.Opt.Rules.Match == "twins"
	if twins {
		n = (n + 1) / 2
		g.Groups = n * 2
	}
	pics := h.pick(cat, &g.Opt, n, g.rng)
	group := 0
	for _, p := range pics {
		tints := 1
		if twins {
			tints = 2
		}
		for t := range tints {
			for k := range g.Size {
				g.cards = append(g.cards, card{group: group, face: Face{Pic: p, Tint: t, Word: g.Opt.Rules.Match == "words" && k == 1}})
			}
			group++
		}
	}
	if g.Opt.Rules.Chaos {
		n := max(2, g.Groups/4)
		if n%2 == 1 {
			n++
		}
		acts := slices.Clone(Actions)
		if len(g.Players) < 2 { // nobody to steal from or wait for
			acts = []string{"bonus", "peek", "swap", "swap", "bonus", "again"}
		}
		g.rng.Shuffle(len(acts), func(i, j int) { acts[i], acts[j] = acts[j], acts[i] })
		for i := range n {
			g.cards = append(g.cards, card{group: -1 - i, face: Face{Action: acts[i%len(acts)]}})
		}
	}
	g.rng.Shuffle(len(g.cards), func(i, j int) { g.cards[i], g.cards[j] = g.cards[j], g.cards[i] })
}

func (g *Game) emit(e Event) { g.events = append(g.events, e) }

// Events returns and clears what happened since the last call.
func (g *Game) Events() []Event {
	e := g.events
	g.events = nil
	return e
}

// Cards returns the public view of the board.
func (g *Game) Cards() []CardView {
	out := make([]CardView, len(g.cards))
	for i, c := range g.cards {
		switch {
		case c.gone:
			out[i] = CardView{S: Gone, F: &g.cards[i].face}
		case c.up || g.Phase == PhasePeek:
			out[i] = CardView{S: Up, F: &g.cards[i].face}
		}
	}
	return out
}

// EndPeek turns the cards face down and starts the first turn.
func (g *Game) EndPeek() {
	if g.Phase != PhasePeek {
		return
	}
	g.Phase = PhasePlay
	for i, c := range g.cards {
		for _, b := range g.brains {
			b.see(i, c, .45) // a short look only
		}
	}
	g.emit(Event{T: "hide"})
	if g.Players[g.Turn].Left { // gone before the first move
		g.next()
		return
	}
	g.emit(Event{T: "turn", P: g.Turn})
}

// Flip turns card i for the player whose turn it is.
func (g *Game) Flip(i int) error {
	if g.Phase != PhasePlay {
		return ErrNotNow
	}
	if i < 0 || i >= len(g.cards) || g.cards[i].up || g.cards[i].gone {
		return ErrBadCard
	}
	c := &g.cards[i]
	p := &g.Players[g.Turn]
	c.up = true
	known := c.seen
	c.seen = true
	for _, b := range g.brains {
		b.see(i, *c, 1)
	}
	g.emit(Event{T: "flip", P: g.Turn, Cards: []int{i}, Faces: []Face{c.face}})
	if c.face.Action != "" {
		g.action(i)
		return nil
	}
	g.open = append(g.open, i)
	if len(g.open) == 1 {
		p.Moves++
		return nil
	}
	first := g.cards[g.open[0]]
	if c.group != first.group {
		g.miss(known)
		return nil
	}
	if len(g.open) == g.Size {
		g.match()
	}
	return nil
}

func (g *Game) match() {
	p := &g.Players[g.Turn]
	for _, k := range g.open {
		g.cards[k].gone, g.cards[k].up = true, false
	}
	p.Pairs++
	p.Streak++
	p.Best = max(p.Best, p.Streak)
	pts := g.points(float64(100*(g.Size-1)) * (1 + .25*float64(min(p.Streak-1, 8))))
	p.Score += pts
	pic := g.cards[g.open[0]].face.Pic
	p.won = append(p.won, pic)
	g.emit(Event{T: "match", P: g.Turn, Cards: g.open, Pic: pic, N: pts, To: p.Streak})
	g.open = nil
	if g.left() == 0 {
		g.finish("clear")
		return
	}
	if !g.Opt.Rules.ExtraTurn {
		g.next()
	}
}

func (g *Game) points(v float64) int { return int(v*g.Diff.Mult/5+.5) * 5 }

func (g *Game) miss(known bool) {
	p := &g.Players[g.Turn]
	p.Misses++
	p.Streak = 0
	g.misses++
	e := Event{T: "miss", P: g.Turn, Cards: slices.Clone(g.open)}
	// Forgetting: a partner of the first card had been seen before.
	first := g.cards[g.open[0]]
	forgot := false
	for i, c := range g.cards {
		if c.group == first.group && !slices.Contains(g.open, i) && c.seen {
			forgot = true
		}
	}
	if g.Opt.Rules.Penalty && (forgot || known) {
		pts := min(p.Score, g.points(20))
		p.Score -= pts
		e.N = -pts
		e.Act = "forgot"
	}
	if g.Lives > 0 && p.Bot == "" {
		g.Lives--
	}
	g.emit(e)
	g.Phase = PhaseShow
}

// EndShow hides a miss and passes the turn.
func (g *Game) EndShow() {
	if g.Phase != PhaseShow {
		return
	}
	for _, k := range g.open {
		g.cards[k].up = false
	}
	g.emit(Event{T: "hide", P: g.Turn, Cards: g.open})
	g.open = nil
	g.Phase = PhasePlay
	if g.Lives == 0 {
		g.finish("lives")
		return
	}
	if r := g.Opt.Rules.Restless; r > 0 && g.misses%r == 0 {
		g.swap(1)
	}
	g.next()
}

// Pass ends the turn without a move (time out in online games).
func (g *Game) Pass() {
	if g.Phase != PhasePlay {
		return
	}
	for _, k := range g.open {
		g.cards[k].up = false
	}
	if len(g.open) > 0 {
		g.emit(Event{T: "hide", P: g.Turn, Cards: g.open})
	}
	g.open = nil
	g.Players[g.Turn].Streak = 0
	g.emit(Event{T: "pass", P: g.Turn})
	g.next()
}

func (g *Game) next() {
	n := len(g.Players)
	for range 2 * n {
		g.Turn = (g.Turn + 1) % n
		if g.Turn == 0 {
			g.Round++
		}
		p := &g.Players[g.Turn]
		if p.Left {
			continue
		}
		if p.Skip && n > 1 {
			p.Skip = false
			g.emit(Event{T: "skipped", P: g.Turn})
			continue
		}
		break
	}
	for _, b := range g.brains {
		b.forget()
	}
	g.emit(Event{T: "turn", P: g.Turn})
}

func (g *Game) left() int {
	n := 0
	for _, c := range g.cards {
		if !c.gone && c.group >= 0 {
			n++
		}
	}
	return n
}

// swap lets n pairs of hidden cards trade places.
func (g *Game) swap(n int) {
	var hidden []int
	for i, c := range g.cards {
		if !c.gone && !c.up {
			hidden = append(hidden, i)
		}
	}
	g.rng.Shuffle(len(hidden), func(i, j int) { hidden[i], hidden[j] = hidden[j], hidden[i] })
	var sw [][2]int
	for k := 0; k+1 < len(hidden) && len(sw) < n; k += 2 {
		a, b := hidden[k], hidden[k+1]
		g.cards[a], g.cards[b] = g.cards[b], g.cards[a]
		for _, br := range g.brains {
			br.swap(a, b)
		}
		sw = append(sw, [2]int{a, b})
	}
	if len(sw) > 0 {
		g.emit(Event{T: "swap", P: g.Turn, Swaps: sw})
	}
}

func (g *Game) action(i int) {
	c := &g.cards[i]
	p := &g.Players[g.Turn]
	c.gone, c.up = true, false
	e := Event{T: "action", P: g.Turn, Cards: []int{i}, Act: c.face.Action}
	switch c.face.Action {
	case "bonus":
		e.N = g.points(150)
		p.Score += e.N
		g.emit(e)
	case "again": // the next match counts as a streak of three
		p.Streak += 2
		g.emit(e)
	case "peek":
		var hid []int
		for k, c := range g.cards {
			if !c.gone && !c.up {
				hid = append(hid, k)
			}
		}
		g.rng.Shuffle(len(hid), func(a, b int) { hid[a], hid[b] = hid[b], hid[a] })
		hid = hid[:min(len(hid), 4)]
		for _, k := range hid {
			e.Cards = append(e.Cards, k)
			e.Faces = append(e.Faces, g.cards[k].face)
			g.cards[k].seen = true
			for _, b := range g.brains {
				b.see(k, g.cards[k], .8)
			}
		}
		g.emit(e)
	case "swap":
		g.emit(e)
		g.swap(3)
	case "steal":
		best := -1
		for k := range g.Players {
			if k != g.Turn && g.Players[k].Pairs > 0 && (best < 0 || g.Players[k].Pairs > g.Players[best].Pairs) {
				best = k
			}
		}
		if best >= 0 {
			v := &g.Players[best]
			e.To, e.N = best, min(v.Score, g.points(100))
			e.Pic = v.won[len(v.won)-1]
			v.won = v.won[:len(v.won)-1]
			v.Pairs--
			v.Score -= e.N
			p.won = append(p.won, e.Pic)
			p.Pairs++
			p.Score += e.N
		} else {
			e.To = -1
		}
		g.emit(e)
	case "skip": // the next player rests
		if n := len(g.Players); n > 1 {
			k := (g.Turn + 1) % n
			for g.Players[k].Left && k != g.Turn {
				k = (k + 1) % n
			}
			if k != g.Turn {
				g.Players[k].Skip = true
			}
			e.To = k
		}
		g.emit(e)
	}
}

// Hint points out a group that can be taken, for a price.
func (g *Game) Hint() error {
	if g.Phase != PhasePlay {
		return ErrNotNow
	}
	if g.Hints <= 0 {
		return ErrNoHints
	}
	groups := map[int][]int{}
	for i, c := range g.cards {
		if !c.gone && c.group >= 0 {
			groups[c.group] = append(groups[c.group], i)
		}
	}
	var pick []int
	if len(g.open) > 0 {
		pick = groups[g.cards[g.open[0]].group]
	} else {
		ids := make([]int, 0, len(groups))
		for k := range groups {
			ids = append(ids, k)
		}
		slices.Sort(ids)
		pick = groups[ids[g.rng.IntN(len(ids))]]
	}
	g.Hints--
	p := &g.Players[g.Turn]
	pts := min(p.Score, g.points(50))
	p.Score -= pts
	g.emit(Event{T: "hint", P: g.Turn, Cards: pick, N: -pts})
	return nil
}

// TimeUp ends a sprint.
func (g *Game) TimeUp() {
	if g.Phase != PhaseOver {
		g.finish("time")
	}
}

// Leave removes a player; the others go on. Reports whether the game goes on.
func (g *Game) Leave(p int) bool {
	if p < 0 || p >= len(g.Players) || g.Phase == PhaseOver {
		return false
	}
	g.Players[p].Left = true
	g.emit(Event{T: "left", P: p})
	humans, active := 0, 0
	for _, q := range g.Players {
		if !q.Left {
			active++
			if q.Bot == "" {
				humans++
			}
		}
	}
	if humans == 0 {
		return false
	}
	if active == 1 {
		g.finish("left")
		return false
	}
	if g.Turn == p {
		if g.Phase == PhaseShow {
			g.EndShow()
		} else if g.Phase == PhasePlay {
			g.Pass()
		}
	}
	return true
}

// timeBonus rewards a solo board cleared faster than par.
func (g *Game) timeBonus(elapsed float64) int {
	par := float64(g.Groups*g.Size) * 3.2
	if elapsed >= par {
		return 0
	}
	return g.points((par - elapsed) / par * float64(g.Groups) * 40)
}

// Clock must be called after a game ended to add the time bonus.
func (g *Game) Clock(elapsed float64) {
	if g.Phase == PhaseOver && g.Result.Reason == "clear" && len(g.Players) == 1 {
		g.Result.Bonus = g.timeBonus(elapsed)
		g.Players[0].Score += g.Result.Bonus
	}
}

func (g *Game) finish(reason string) {
	g.Phase = PhaseOver
	r := Result{Reason: reason, Winners: []int{}}
	if len(g.Players) == 1 {
		r.Won = reason == "clear"
		if r.Won {
			r.Winners = []int{0}
			r.Stars = g.stars()
		}
	} else {
		best := -1
		for i, p := range g.Players {
			if p.Left {
				continue
			}
			switch {
			case best < 0 || better(p, g.Players[best]):
				best = i
				r.Winners = []int{i}
			case !better(g.Players[best], p):
				r.Winners = append(r.Winners, i)
			}
		}
		for _, w := range r.Winners {
			if g.Players[w].Bot == "" {
				r.Won = true
			}
		}
		if r.Won && g.Opt.Mode == "campaign" {
			r.Stars = 2
			if len(r.Winners) == 1 && g.Players[0].Pairs*2 > g.Groups+2 {
				r.Stars = 3
			}
		}
	}
	g.Result = r
	g.emit(Event{T: "over"})
}

// better ranks by pairs, then by score.
func better(a, b Player) bool {
	if a.Pairs != b.Pairs {
		return a.Pairs > b.Pairs
	}
	return a.Score > b.Score
}

func (g *Game) stars() int {
	limit := [2]int{g.Groups * 3 / 4, g.Groups * 5 / 4}
	m := g.Players[0].Misses
	switch {
	case m <= limit[0]:
		return 3
	case m <= limit[1]:
		return 2
	}
	return 1
}
