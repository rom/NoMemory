package game

import (
	"math/rand/v2"
	"slices"
)

// Bot describes how well an opponent remembers.
type Bot struct {
	ID     string  `json:"id"`
	Notice float64 `json:"-"` // chance to memorize a card that is shown
	Keep   float64 `json:"-"` // chance to still know a card after a turn
	Mixup  float64 `json:"-"` // chance to remember a neighbouring place instead
	Think  [2]int  `json:"-"` // milliseconds before a card is turned
}

// Bots from forgetful to frightening.
var Bots = []Bot{
	{"goldie", .30, .55, .25, [2]int{900, 2000}},
	{"gnorman", .50, .75, .15, [2]int{900, 1900}},
	{"karin", .68, .87, .09, [2]int{700, 1500}},
	{"gunvor", .80, .93, .05, [2]int{800, 1500}},
	{"dennis", .90, .97, .02, [2]int{1000, 2100}},
	{"ella", .985, 1, 0, [2]int{600, 1100}},
}

var bots = func() map[string]Bot {
	m := map[string]Bot{}
	for _, b := range Bots {
		m[b.ID] = b
	}
	return m
}()

// brain is what one opponent believes about the board. It only ever learns
// from cards that were face up: the computer does not cheat.
type brain struct {
	Bot
	known map[int]int // place -> group
	rng   *rand.Rand
}

func newBrain(id string, rng *rand.Rand) *brain {
	return &brain{Bot: bots[id], known: map[int]int{}, rng: rng}
}

func (b *brain) see(i int, c card, care float64) {
	if b.rng.Float64() > b.Notice*care {
		return
	}
	if b.rng.Float64() < b.Mixup {
		i += b.rng.IntN(3) - 1
	}
	b.known[i] = c.group
}

func (b *brain) forget() {
	places := make([]int, 0, len(b.known))
	for i := range b.known {
		places = append(places, i)
	}
	slices.Sort(places) // a stable order keeps games reproducible
	for _, i := range places {
		if b.rng.Float64() > b.Keep {
			delete(b.known, i)
		}
	}
}

func (b *brain) swap(i, j int) {
	// everybody saw the cards move, but not everybody keeps up
	if b.rng.Float64() > b.Notice {
		delete(b.known, i)
		delete(b.known, j)
		return
	}
	a, aok := b.known[i]
	c, cok := b.known[j]
	delete(b.known, i)
	delete(b.known, j)
	if aok {
		b.known[j] = a
	}
	if cok {
		b.known[i] = c
	}
}

// BotTurn reports whether a computer player is to move, and how long it
// "thinks" (milliseconds).
func (g *Game) BotTurn() (int, bool) {
	b := g.brains[g.Turn]
	if b == nil || g.Phase != PhasePlay {
		return 0, false
	}
	return b.Think[0] + g.rng.IntN(b.Think[1]-b.Think[0]), true
}

// BotMove chooses a card for the computer player whose turn it is.
func (g *Game) BotMove() int {
	b := g.brains[g.Turn]
	var hidden []int
	for i, c := range g.cards {
		if !c.gone && !c.up {
			hidden = append(hidden, i)
		}
	}
	if len(hidden) == 0 {
		return -1
	}
	if b == nil {
		return hidden[g.rng.IntN(len(hidden))]
	}
	byGroup := map[int][]int{}
	var unknown []int
	for _, i := range hidden {
		if k, ok := b.known[i]; ok {
			byGroup[k] = append(byGroup[k], i)
		} else {
			unknown = append(unknown, i)
		}
	}
	anyOf := func(s []int) int { return s[g.rng.IntN(len(s))] }
	if len(g.open) > 0 {
		if s := byGroup[g.cards[g.open[0]].group]; len(s) > 0 {
			return anyOf(s)
		}
		if len(unknown) > 0 {
			return anyOf(unknown)
		}
		return anyOf(hidden)
	}
	for _, i := range hidden { // a complete group in memory?
		if k, ok := b.known[i]; ok && len(byGroup[k]) >= g.Size {
			return i
		}
	}
	if len(unknown) > 0 {
		return anyOf(unknown)
	}
	return anyOf(hidden)
}
