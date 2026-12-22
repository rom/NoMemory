package game

import "fmt"

// Level is one step of the campaign ("the Tour of Forgetting").
type Level struct {
	N      int      `json:"n"`
	Scene  string   `json:"scene"`
	Preset string   `json:"preset"`
	Diff   string   `json:"difficulty"`
	Pairs  int      `json:"pairs"`
	Bots   []string `json:"bots,omitempty"` // a boss level when not empty
	Misses [2]int   `json:"misses"`         // at most this many misses for 3 and 2 stars
}

// Levels is the whole campaign: five levels in each scene, the fifth
// against the locals.
var Levels = makeLevels()

func makeLevels() []Level {
	presets := [][]string{
		{"classic", "classic", "words", "lives"},
		{"classic", "sprint", "chaos", "lives"},
		{"words", "restless", "lives", "sprint"},
		{"twins", "sprint", "chaos", "triplets"},
		{"restless", "words", "twins", "lives"},
		{"chaos", "sprint", "triplets", "restless"},
		{"twins", "triplets", "chaos", "sprint"},
	}
	bosses := [][]string{{"goldie"}, {"gnorman"}, {"gunvor"}, {"karin"}, {"dennis"}, {"dennis", "gunvor"}, {"ella"}}
	diffs := []string{"supereasy", "easy", "normal", "normal", "hard", "superhard", "insane"}
	var out []Level
	for s, scene := range Scenes {
		for i := range 5 {
			l := Level{N: len(out) + 1, Scene: scene, Diff: diffs[s], Pairs: 4 + s*2 + i}
			if i < 4 {
				l.Preset = presets[s][i]
			} else {
				l.Preset, l.Bots = "classic", bosses[s]
				l.Pairs = 6 + s*2
			}
			if l.Preset == "twins" && l.Pairs%2 == 1 {
				l.Pairs++
			}
			l.Misses = [2]int{l.Pairs * 3 / 4, l.Pairs * 5 / 4}
			out = append(out, l)
		}
	}
	return out
}

// LevelAt returns level n (1-based).
func LevelAt(n int) (Level, error) {
	if n < 1 || n > len(Levels) {
		return Level{}, fmt.Errorf("no level %d", n)
	}
	return Levels[n-1], nil
}

func (l Level) options(name string) Options {
	o := Options{Mode: "campaign", Difficulty: l.Diff, Preset: l.Preset, Scene: l.Scene, Level: l.N, Players: []PlayerSpec{{Name: name}}}
	for _, b := range l.Bots {
		o.Players = append(o.Players, PlayerSpec{Name: "", Bot: b})
	}
	return o
}
