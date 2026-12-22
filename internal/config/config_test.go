package config

import (
	"io"
	"os"
	"path/filepath"
	"testing"
)

func load(t *testing.T, file string, env map[string]string, args ...string) (*Config, error) {
	t.Helper()
	if file != "" {
		p := filepath.Join(t.TempDir(), "c.json")
		if err := os.WriteFile(p, []byte(file), 0o600); err != nil {
			t.Fatal(err)
		}
		args = append(args, "-config", p)
	}
	return Load(args, func(k string) string { return env[k] }, io.Discard)
}

func TestPrecedence(t *testing.T) {
	file := `{"//": "a comment", "port": 1111, "listen": "0.0.0.0", "default-lang": "sv", "room-idle": "5m", "trusted-proxies": ["10.0.0.0/8", "::1"]}`
	c, err := load(t, file, map[string]string{"NOMEMORY_PORT": "2222", "NOMEMORY_DEFAULT_LANG": "en"}, "-port", "3333")
	if err != nil {
		t.Fatal(err)
	}
	if c.Port != 3333 || c.Listen != "0.0.0.0" || c.Lang != "en" || c.RoomIdle.Minutes() != 5 || len(c.Proxies) != 2 {
		t.Fatalf("%+v", c)
	}
	// what is printed can be read back
	again, err := load(t, string(c.JSON()), nil)
	if err != nil || string(again.JSON()) != string(c.JSON()) {
		t.Fatal("print-config is not a valid configuration", err)
	}
}

func TestErrors(t *testing.T) {
	for _, file := range []string{`{"prot": 1}`, `{"port": 70000}`, `{"port": "x"}`, `{`, `{"tls-cert": "a"}`, `{"version": true}`, `{"default-lang": "xx"}`, `{"http-redirect-port": 80}`} {
		if _, err := load(t, file, nil); err == nil {
			t.Errorf("%s accepted", file)
		}
	}
}
