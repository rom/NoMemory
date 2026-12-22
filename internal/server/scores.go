package server

import (
	"encoding/json"
	"errors"
	"io/fs"
	"log/slog"
	"os"
	"path/filepath"
	"slices"
	"sync"
	"time"

	"github.com/rom/nomemory/internal/game"
)

// Score is a line of the top list.
type Score struct {
	Name       string    `json:"name"`
	Score      int       `json:"score"`
	Date       time.Time `json:"date"`
	Difficulty string    `json:"difficulty"`
	Preset     string    `json:"preset"`
	Series     string    `json:"series"`
	Mode       string    `json:"mode"`
	Misses     int       `json:"misses"`
	Seconds    int       `json:"seconds"`
}

type state struct {
	Scores  []Score      `json:"scores"`
	History game.History `json:"history"`
}

// store keeps the top list and the history of deals in one JSON file.
type store struct {
	mu   sync.Mutex
	path string // "" = memory only
	keep int
	log  *slog.Logger
	st   state
}

func openStore(dir string, keep int, log *slog.Logger) (*store, error) {
	s := &store{keep: keep, log: log}
	if dir == "" {
		return s, nil
	}
	if err := os.MkdirAll(dir, 0o700); err != nil {
		return nil, err
	}
	s.path = filepath.Join(dir, "nomemory.json")
	b, err := os.ReadFile(s.path)
	switch {
	case errors.Is(err, fs.ErrNotExist):
	case err != nil:
		return nil, err
	default:
		if err := json.Unmarshal(b, &s.st); err != nil {
			bad := s.path + ".damaged"
			log.Error("top list is damaged, starting a new one", "kept", bad, "err", err)
			s.st = state{}
			if err := os.Rename(s.path, bad); err != nil {
				return nil, err
			}
		}
	}
	return s, nil
}

// save writes the file atomically; the lock is held.
func (s *store) save() {
	if s.path == "" {
		return
	}
	b, err := json.Marshal(s.st)
	if err == nil {
		tmp := s.path + ".new"
		if err = os.WriteFile(tmp, b, 0o600); err == nil {
			err = os.Rename(tmp, s.path)
		}
	}
	if err != nil {
		s.log.Error("cannot save the top list", "err", err)
	}
}

// add inserts a score and returns its place in its difficulty (0 = not on the list).
func (s *store) add(e Score) int {
	s.mu.Lock()
	defer s.mu.Unlock()
	place, n := 1, 0
	at := len(s.st.Scores)
	for i, o := range s.st.Scores {
		if o.Score < e.Score && at == len(s.st.Scores) {
			at = i
		}
		if o.Difficulty == e.Difficulty {
			n++
			if o.Score >= e.Score {
				place++
			}
		}
	}
	if place > s.keep {
		return 0
	}
	s.st.Scores = slices.Insert(s.st.Scores, at, e)
	if n+1 > s.keep {
		for i := len(s.st.Scores) - 1; i >= 0; i-- {
			if s.st.Scores[i].Difficulty == e.Difficulty {
				s.st.Scores = slices.Delete(s.st.Scores, i, i+1)
				break
			}
		}
	}
	s.save()
	return place
}

// top returns the best scores of a difficulty, or of all.
func (s *store) top(difficulty string) []Score {
	s.mu.Lock()
	defer s.mu.Unlock()
	out := []Score{}
	for _, e := range s.st.Scores {
		if (difficulty == "all" || e.Difficulty == difficulty) && len(out) < s.keep {
			out = append(out, e)
		}
	}
	return out
}
