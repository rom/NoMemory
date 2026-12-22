package game

import (
	"math/rand/v2"
	"slices"
	"strings"
)

// History remembers the latest deals, so that no two sessions get the same
// setup and fresh pictures are preferred.
type History struct {
	Sets  []string       `json:"sets"` // the latest deals, as sorted id lists
	Age   map[string]int `json:"age"`  // picture -> number of the deal that last used it
	Count int            `json:"count"`
}

const historySets = 200

// pick chooses n different pictures from several decks.
func (h *History) pick(cat *Catalog, o *Options, n int, rng *rand.Rand) []string {
	decks := o.Decks
	chosen := len(decks) > 0
	if !chosen {
		decks = cat.DecksOf(o.Series)
	}
	if h.Age == nil {
		h.Age = map[string]int{}
	}
	var best []string
	for range 20 {
		best = h.try(cat, decks, chosen, n, rng)
		if !slices.Contains(h.Sets, key(best)) {
			break
		}
	}
	h.Count++
	for _, id := range best {
		h.Age[id] = h.Count
	}
	h.Sets = append(h.Sets, key(best))
	if len(h.Sets) > historySets {
		h.Sets = h.Sets[len(h.Sets)-historySets:]
	}
	return best
}

func key(ids []string) string {
	s := slices.Clone(ids)
	slices.Sort(s)
	return strings.Join(s, " ")
}

func (h *History) try(cat *Catalog, decks []string, chosen bool, n int, rng *rand.Rand) []string {
	decks = slices.Clone(decks)
	rng.Shuffle(len(decks), func(i, j int) { decks[i], decks[j] = decks[j], decks[i] })
	if !chosen { // a surprise mix of three to six decks
		k := min(len(decks), 3+rng.IntN(4))
		k = min(len(decks), max(k, (n+5)/6))
		decks = decks[:k]
	}
	// each deck in random order, long unused pictures first
	piles := make([][]string, len(decks))
	for i, d := range decks {
		p := slices.Clone(cat.byDeck[d])
		rng.Shuffle(len(p), func(a, b int) { p[a], p[b] = p[b], p[a] })
		slices.SortStableFunc(p, func(a, b string) int { return h.bucket(a) - h.bucket(b) })
		piles[i] = p
	}
	var out []string
	for len(out) < n {
		progress := false
		for i := range piles {
			if len(out) < n && len(piles[i]) > 0 {
				out = append(out, piles[i][0])
				piles[i] = piles[i][1:]
				progress = true
			}
		}
		if !progress { // too few pictures in the chosen decks: borrow from the others
			rest := cat.DecksOf("mix")
			rng.Shuffle(len(rest), func(a, b int) { rest[a], rest[b] = rest[b], rest[a] })
			for _, d := range rest {
				for _, id := range cat.byDeck[d] {
					if len(out) < n && !slices.Contains(out, id) {
						out = append(out, id)
					}
				}
			}
			return out
		}
	}
	return out
}

// bucket is 0 for pictures not seen in the last deals.
func (h *History) bucket(id string) int {
	last, ok := h.Age[id]
	switch {
	case !ok || h.Count-last > 6:
		return 0
	case h.Count-last > 2:
		return 1
	}
	return 2
}
