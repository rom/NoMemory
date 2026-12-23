package game

import (
	"fmt"
	"slices"
	"time"
)

// Difficulty decides the size of the board and what a point is worth.
type Difficulty struct {
	ID    string  `json:"id"`
	Pairs int     `json:"pairs"`
	Peek  int     `json:"peek"`  // seconds all cards are shown at the start; 0 = never
	Show  int     `json:"show"`  // milliseconds a miss stays face up
	Mult  float64 `json:"mult"`  // score multiplier
	Hints int     `json:"hints"` // solo and hot-seat games
	Bot   string  `json:"bot"`   // the default opponent
	Lives int     `json:"lives"` // "lives" rule: misses allowed
	Time  int     `json:"time"`  // "sprint" rule: seconds
}

// Difficulties from super easy to insane.
var Difficulties = []Difficulty{
	{"supereasy", 6, 10, 1900, .5, 5, "goldie", 12, 90},
	{"easy", 8, 8, 1600, .75, 4, "gnorman", 13, 100},
	{"normal", 12, 6, 1400, 1, 3, "karin", 18, 150},
	{"hard", 18, 0, 1200, 1.5, 2, "gunvor", 28, 210},
	{"superhard", 24, 0, 1000, 2, 1, "dennis", 38, 270},
	{"insane", 30, 0, 800, 3, 0, "ella", 48, 330},
}

// Scenes are the places the game is played in, in campaign order.
var Scenes = []string{"kindergarten", "garden", "livingroom", "cafe", "beach", "club", "lounge"}

// Series are the card series a player can choose.
var Series = []string{"kids", "grownup", "mix"}

// Modes of play.
var Modes = []string{"solo", "bots", "hotseat", "online", "campaign", "demo"}

// Preset is a named ruleset.
type Preset struct {
	ID    string `json:"id"`
	Rules Rules  `json:"rules"`
}

// Rules can be combined freely; Presets name the common combinations.
type Rules struct {
	// Kind of match: "pairs", "triplets", "words" (picture + its name) or
	// "twins" (every motif exists in two colourings that do not match).
	Match     string `json:"match"`
	ExtraTurn bool   `json:"extraTurn"` // a match gives another turn
	Peek      bool   `json:"peek"`      // show all cards at the start
	Restless  int    `json:"restless"`  // every n:th miss two hidden cards trade places
	Lives     bool   `json:"lives"`     // limited number of misses
	Sprint    bool   `json:"sprint"`    // against the clock
	Chaos     bool   `json:"chaos"`     // action cards
	Penalty   bool   `json:"penalty"`   // points off for forgetting a card already seen
}

// Presets in menu order.
var Presets = []Preset{
	{"classic", Rules{Match: "pairs", ExtraTurn: true, Peek: true, Penalty: true}},
	{"polite", Rules{Match: "pairs", Peek: true}},
	{"triplets", Rules{Match: "triplets", ExtraTurn: true, Peek: true, Penalty: true}},
	{"words", Rules{Match: "words", ExtraTurn: true, Peek: true, Penalty: true}},
	{"twins", Rules{Match: "twins", ExtraTurn: true, Peek: true, Penalty: true}},
	{"restless", Rules{Match: "pairs", ExtraTurn: true, Peek: true, Restless: 2, Penalty: true}},
	{"lives", Rules{Match: "pairs", ExtraTurn: true, Peek: true, Lives: true, Penalty: true}},
	{"sprint", Rules{Match: "pairs", ExtraTurn: true, Peek: true, Sprint: true, Penalty: true}},
	{"chaos", Rules{Match: "pairs", ExtraTurn: true, Peek: true, Chaos: true, Penalty: true}},
}

// PlayerSpec describes a seat.
type PlayerSpec struct {
	Name string `json:"name"`
	Bot  string `json:"bot,omitempty"` // "" = human
}

// Options is everything a player chooses before a game.
type Options struct {
	Mode       string       `json:"mode"`
	Difficulty string       `json:"difficulty"`
	Preset     string       `json:"preset"`
	Rules      Rules        `json:"rules"`
	Series     string       `json:"series"`
	Decks      []string     `json:"decks,omitempty"` // empty = a surprise
	Scene      string       `json:"scene"`           // "" = a surprise
	Players    []PlayerSpec `json:"players"`
	Level      int          `json:"level,omitempty"` // campaign
	TurnTime   int          `json:"turnTime,omitempty"`
	PeekTime   int          `json:"peekTime,omitempty"` // seconds all cards are shown at the start; 0 = as the difficulty says
}

// MaxPlayers around the table.
const MaxPlayers = 6

// MaxPeekTime is the longest look at the cards a player can choose, in seconds.
const MaxPeekTime = 60

// FindDifficulty returns the named difficulty, or normal.
func FindDifficulty(id string) Difficulty {
	for _, d := range Difficulties {
		if d.ID == id {
			return d
		}
	}
	return Difficulties[2]
}

// FindPreset returns the rules of a preset.
func FindPreset(id string) (Rules, bool) {
	for _, p := range Presets {
		if p.ID == id {
			return p.Rules, true
		}
	}
	return Rules{}, false
}

// Normalize checks the options and fills in defaults.
func (o *Options) Normalize(cat *Catalog) error {
	if !slices.Contains(Modes, o.Mode) {
		return fmt.Errorf("unknown mode %q", o.Mode)
	}
	if o.Mode == "campaign" {
		l, err := LevelAt(o.Level)
		if err != nil {
			return err
		}
		name := ""
		if len(o.Players) > 0 {
			name = o.Players[0].Name
		}
		series, peek := o.Series, o.PeekTime
		*o = l.options(name)
		o.Series, o.PeekTime = series, peek
	}
	o.Difficulty = FindDifficulty(o.Difficulty).ID
	if r, ok := FindPreset(o.Preset); ok {
		o.Rules = r
	} else {
		o.Preset = "custom"
	}
	switch o.Rules.Match {
	case "pairs", "triplets", "words", "twins":
	default:
		o.Rules.Match = "pairs"
	}
	o.Rules.Restless = min(max(o.Rules.Restless, 0), 5)
	if !slices.Contains(Series, o.Series) {
		o.Series = "kids"
	}
	if o.Scene != "" && !slices.Contains(Scenes, o.Scene) {
		return fmt.Errorf("unknown scene %q", o.Scene)
	}
	var decks []string
	for _, d := range o.Decks {
		if _, ok := cat.deck[d]; ok && !slices.Contains(decks, d) {
			decks = append(decks, d)
		}
	}
	o.Decks = decks
	if len(o.Players) > MaxPlayers {
		return fmt.Errorf("at most %d players", MaxPlayers)
	}
	for i := range o.Players {
		p := &o.Players[i]
		p.Name = CleanName(p.Name)
		if p.Bot != "" {
			if _, ok := bots[p.Bot]; !ok {
				return fmt.Errorf("unknown opponent %q", p.Bot)
			}
		}
	}
	o.TurnTime = min(max(o.TurnTime, 0), 120)
	o.PeekTime = min(max(o.PeekTime, 0), MaxPeekTime)
	return nil
}

// PeekFor is how long all cards are shown at the start: the time the player
// chose or that of the difficulty, and a little more for every pair, as it
// takes a while to deal them.
func (g *Game) PeekFor() time.Duration {
	s := g.Diff.Peek
	if g.Opt.PeekTime > 0 {
		s = g.Opt.PeekTime
	}
	return time.Duration(s)*time.Second + time.Duration(g.Groups)*120*time.Millisecond
}

// CleanName removes control characters and limits the length of a name.
func CleanName(s string) string {
	var out []rune
	for _, r := range s {
		if r < 32 || r == 127 || (r >= 0x80 && r < 0xa0) || (r >= 0x200b && r <= 0x200f) || (r >= 0x202a && r <= 0x202e) || (r >= 0x2060 && r <= 0x206f) || r == 0xfeff {
			continue
		}
		if len(out) == 0 && r == ' ' {
			continue
		}
		out = append(out, r)
		if len(out) == 16 {
			break
		}
	}
	for len(out) > 0 && out[len(out)-1] == ' ' {
		out = out[:len(out)-1]
	}
	return string(out)
}
