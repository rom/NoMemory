package game

import (
	"math/rand/v2"
	"os"
	"testing"
	"time"
)

func catalog(t testing.TB) *Catalog {
	b, err := os.ReadFile("../../web/assets/cards.json")
	if err != nil {
		t.Fatal(err)
	}
	c, err := ParseCatalog(b)
	if err != nil {
		t.Fatal(err)
	}
	return c
}

func deal(t testing.TB, o Options, seed uint64) *Game {
	cat := catalog(t)
	if err := o.Normalize(cat); err != nil {
		t.Fatal(err)
	}
	return New(cat, o, &History{}, rand.New(rand.NewPCG(seed, 1)))
}

// playOut lets every seat play like a bot until the game ends.
func playOut(t testing.TB, g *Game) int {
	g.EndPeek()
	for n := range 20000 {
		switch g.Phase {
		case PhaseOver:
			return n
		case PhaseShow:
			g.EndShow()
			continue
		}
		if g.brains[g.Turn] == nil {
			g.brains[g.Turn] = newBrain("karin", g.rng)
		}
		if err := g.Flip(g.BotMove()); err != nil {
			t.Fatal(err)
		}
	}
	t.Fatal("game never ended")
	return 0
}

func TestEveryRulesetAndDifficultyCanBePlayed(t *testing.T) {
	for _, p := range Presets {
		for _, d := range Difficulties {
			for _, players := range [][]PlayerSpec{{{Name: "a"}}, {{Name: "a"}, {Bot: d.Bot}}, {{Name: "a"}, {Name: "b"}, {Name: "c"}, {Bot: "ella"}}} {
				g := deal(t, Options{Mode: "bots", Difficulty: d.ID, Preset: p.ID, Players: players}, 7)
				playOut(t, g)
				if g.Result.Reason == "clear" && g.left() != 0 {
					t.Fatalf("%s/%s: cards left", p.ID, d.ID)
				}
				pairs := 0
				for _, q := range g.Players {
					pairs += q.Pairs
					if q.Score < 0 {
						t.Fatalf("%s/%s: negative score", p.ID, d.ID)
					}
				}
				if g.Result.Reason == "clear" && pairs != g.Groups {
					t.Fatalf("%s/%s: %d groups taken of %d", p.ID, d.ID, pairs, g.Groups)
				}
			}
		}
	}
}

func TestCampaignLevels(t *testing.T) {
	if len(Levels) != 35 {
		t.Fatalf("%d levels", len(Levels))
	}
	for _, l := range Levels {
		g := deal(t, Options{Mode: "campaign", Level: l.N, Series: "grownup", Players: []PlayerSpec{{Name: "x"}}}, uint64(l.N))
		if g.Opt.Scene != l.Scene || len(g.Players) != 1+len(l.Bots) || g.Opt.Series != "grownup" {
			t.Fatalf("level %d: %+v", l.N, g.Opt)
		}
		playOut(t, g)
	}
}

func TestHiddenCardsStayHidden(t *testing.T) {
	g := deal(t, Options{Mode: "solo", Difficulty: "hard", Preset: "chaos", Players: []PlayerSpec{{Name: "a"}}}, 3)
	for i, c := range g.Cards() {
		if c.S != Down || c.F != nil {
			t.Fatalf("card %d leaks", i)
		}
	}
	for _, e := range g.Events() {
		if len(e.Faces) > 0 {
			t.Fatal("event leaks faces")
		}
	}
}

func TestNoTwoSessionsAlike(t *testing.T) {
	cat := catalog(t)
	h := &History{}
	rng := rand.New(rand.NewPCG(1, 2))
	for _, series := range Series {
		seen := map[string]bool{}
		for range 60 {
			o := Options{Mode: "solo", Difficulty: "supereasy", Preset: "classic", Series: series, Players: []PlayerSpec{{Name: "a"}}}
			if err := o.Normalize(cat); err != nil {
				t.Fatal(err)
			}
			g := New(cat, o, h, rng)
			var ids []string
			decks := map[string]bool{}
			for _, c := range g.cards {
				ids = append(ids, c.face.Pic)
				for _, p := range cat.Cards {
					if p.ID == c.face.Pic {
						decks[p.Deck] = true
						if s := cat.deck[p.Deck].Series; series != "mix" && s != series {
							t.Fatalf("%s card in a %s game", s, series)
						}
					}
				}
			}
			if len(decks) < 2 {
				t.Fatal("only one category in play")
			}
			if seen[key(ids)] {
				t.Fatal("the same setup twice")
			}
			seen[key(ids)] = true
		}
	}
}

func TestBetterBotsWinMore(t *testing.T) {
	prev := 1 << 30
	for _, b := range Bots {
		total := 0
		for s := range uint64(40) {
			g := deal(t, Options{Mode: "solo", Difficulty: "normal", Preset: "classic", Players: []PlayerSpec{{Name: "a"}}}, s)
			g.brains[0] = newBrain(b.ID, g.rng)
			playOut(t, g)
			total += g.Players[0].Misses
		}
		t.Logf("%-8s %.1f misses", b.ID, float64(total)/40)
		if total >= prev {
			t.Errorf("%s is not better than the one before", b.ID)
		}
		prev = total
	}
}

func TestTurnsExtraTurnAndStreak(t *testing.T) {
	for _, extra := range []bool{true, false} {
		preset := "polite"
		if extra {
			preset = "classic"
		}
		g := deal(t, Options{Mode: "hotseat", Difficulty: "hard", Preset: preset, Players: []PlayerSpec{{Name: "a"}, {Name: "b"}}}, 5)
		who := g.Turn
		a, b := partners(g)
		if g.Flip(a) != nil || g.Flip(b) != nil {
			t.Fatal("legal moves refused")
		}
		if g.Players[who].Pairs != 1 || (g.Turn == who) != extra {
			t.Fatalf("extra=%v turn=%d who=%d", extra, g.Turn, who)
		}
		if g.Flip(a) != ErrBadCard || g.Flip(-1) != ErrBadCard || g.Flip(999) != ErrBadCard {
			t.Fatal("illegal move accepted")
		}
	}
}

func partners(g *Game) (int, int) {
	for i := range g.cards {
		for j := range i {
			if g.cards[i].group == g.cards[j].group && !g.cards[i].gone && g.cards[i].group >= 0 {
				return j, i
			}
		}
	}
	return -1, -1
}

func TestLivesSprintLeaveAndHints(t *testing.T) {
	g := deal(t, Options{Mode: "solo", Difficulty: "hard", Preset: "lives", Players: []PlayerSpec{{Name: "a"}}}, 9)
	for g.Phase != PhaseOver {
		for i := range g.cards { // always miss
			if len(g.open) == 0 {
				_ = g.Flip(0)
			} else if g.cards[i].group != g.cards[0].group {
				_ = g.Flip(i)
				break
			}
		}
		g.EndShow()
	}
	if g.Result.Reason != "lives" || g.Result.Won {
		t.Fatalf("%+v", g.Result)
	}

	g = deal(t, Options{Mode: "solo", Difficulty: "normal", Preset: "sprint", Players: []PlayerSpec{{Name: "a"}}}, 9)
	g.EndPeek()
	for range g.Diff.Hints {
		if err := g.Hint(); err != nil {
			t.Fatal(err)
		}
	}
	if g.Hint() != ErrNoHints {
		t.Fatal("too many hints")
	}
	g.TimeUp()
	if g.Result.Reason != "time" || g.Result.Won {
		t.Fatalf("%+v", g.Result)
	}

	g = deal(t, Options{Mode: "online", Difficulty: "hard", Preset: "classic", Players: []PlayerSpec{{Name: "a"}, {Name: "b"}, {Name: "c"}}}, 9)
	if !g.Leave(g.Turn) || g.Players[g.Turn].Left {
		t.Fatal("the turn must move on when a player leaves")
	}
}

func TestCleanName(t *testing.T) {
	for in, want := range map[string]string{"  Åsa \n": "Åsa", "a\u202eb": "ab", "0123456789abcdefgh": "0123456789abcdef", "\x00": ""} {
		if got := CleanName(in); got != want {
			t.Errorf("%q -> %q", in, got)
		}
	}
}

func TestPeekTime(t *testing.T) {
	for _, c := range []struct {
		diff         string
		choice, want int // seconds
	}{{"supereasy", 0, 10}, {"easy", 0, 8}, {"normal", 0, 6}, {"normal", 20, 20}, {"normal", 999, MaxPeekTime}, {"normal", -5, 6}} {
		g := deal(t, Options{Mode: "solo", Difficulty: c.diff, Preset: "classic", PeekTime: c.choice, Players: []PlayerSpec{{Name: "a"}}}, 3)
		if want := time.Duration(c.want)*time.Second + time.Duration(g.Groups)*120*time.Millisecond; g.Phase != PhasePeek || g.PeekFor() != want {
			t.Errorf("%+v: %v %v", c, g.Phase, g.PeekFor())
		}
	}
	if g := deal(t, Options{Mode: "solo", Difficulty: "hard", Preset: "classic", PeekTime: 20, Players: []PlayerSpec{{Name: "a"}}}, 3); g.Phase == PhasePeek {
		t.Error("hard shows the cards")
	}
	if g := deal(t, Options{Mode: "campaign", Level: 1, PeekTime: 15, Players: []PlayerSpec{{Name: "a"}}}, 3); g.Opt.PeekTime != 15 {
		t.Error("the campaign forgets the choice")
	}
}
