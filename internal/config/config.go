// Package config reads the settings from defaults, a JSON file, environment
// variables and the command line, in that order. Every command line flag is
// also a key of the file ("port") and a variable (NOMEMORY_PORT).
package config

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/netip"
	"os"
	"slices"
	"strings"
	"time"
)

// Config is every setting of the server.
type Config struct {
	File string

	Listen string
	Port   int

	TLSCert, TLSKey string
	RedirectPort    int
	ACMEWebroot     string
	HSTS            bool

	DataDir        string
	WebDir         string
	TrustedProxies string
	FrameAncestors string

	Online      bool
	MaxRooms    int
	MaxStreams  int
	RoomIdle    time.Duration
	TurnTime    int
	RateLimit   float64
	RateBurst   int
	ScoresKept  int
	ShutdownFor time.Duration

	Lang, Difficulty, Ruleset, Series, Scene, View, Theme string
	DemoAfter                                             int
	Kiosk                                                 bool

	LogLevel string
	LogJSON  bool

	Sandbox, SandboxStrict      bool
	Landlock, Seccomp, DropCaps bool
	User, Group                 string

	CheckConfig, PrintConfig, Version bool

	Proxies []netip.Prefix

	fs *flag.FlagSet
}

// notInFile are flags that make no sense in a configuration file.
var notInFile = []string{"config", "check-config", "print-config", "version"}

func (c *Config) flags(out io.Writer) *flag.FlagSet {
	fs := flag.NewFlagSet("nomemory", flag.ContinueOnError)
	fs.SetOutput(out)
	fs.StringVar(&c.File, "config", "", "configuration `file` (JSON, same names as the flags)")
	fs.StringVar(&c.Listen, "listen", "127.0.0.1", "`address` to listen on; 0.0.0.0 or :: for the whole network")
	fs.IntVar(&c.Port, "port", 8080, "TCP `port` (0 = any free port)")
	fs.StringVar(&c.TLSCert, "tls-cert", "", "certificate chain `file` (PEM); turns on HTTPS")
	fs.StringVar(&c.TLSKey, "tls-key", "", "private key `file` (PEM)")
	fs.IntVar(&c.RedirectPort, "http-redirect-port", 0, "also listen here and redirect plain HTTP to HTTPS (0 = off)")
	fs.StringVar(&c.ACMEWebroot, "acme-webroot", "", "`directory` with .well-known/acme-challenge for Let's Encrypt")
	fs.BoolVar(&c.HSTS, "hsts", false, "send Strict-Transport-Security (only with a publicly trusted certificate)")
	fs.StringVar(&c.DataDir, "data-dir", "data", "`directory` for the top list; empty = keep it in memory only")
	fs.StringVar(&c.WebDir, "web-dir", "", "serve the client from this `directory` instead of the built-in files (development)")
	fs.StringVar(&c.TrustedProxies, "trusted-proxies", "", "comma separated CIDR `list` whose X-Forwarded-For is believed")
	fs.StringVar(&c.FrameAncestors, "frame-ancestors", "'self'", "who may show the game in a frame (CSP `sources`)")
	fs.BoolVar(&c.Online, "online", true, "allow games between browsers")
	fs.IntVar(&c.MaxRooms, "max-rooms", 500, "games running at the same time")
	fs.IntVar(&c.MaxStreams, "max-streams", 2000, "open event streams")
	fs.DurationVar(&c.RoomIdle, "room-idle", 30*time.Minute, "forget games without activity after this `time`")
	fs.IntVar(&c.TurnTime, "turn-time", 45, "`seconds` per turn in online games (0 = no limit)")
	fs.Float64Var(&c.RateLimit, "rate-limit", 25, "API requests per second and address (0 = no limit)")
	fs.IntVar(&c.RateBurst, "rate-burst", 80, "API requests an address may send at once")
	fs.IntVar(&c.ScoresKept, "scores-kept", 10, "length of the top list per difficulty")
	fs.DurationVar(&c.ShutdownFor, "shutdown-timeout", 3*time.Second, "`time` to finish requests at shutdown")
	fs.StringVar(&c.Lang, "default-lang", "", "language before the player chooses: en, sv or empty for the browser's")
	fs.StringVar(&c.Difficulty, "default-difficulty", "normal", "supereasy, easy, normal, hard, superhard or insane")
	fs.StringVar(&c.Ruleset, "default-ruleset", "classic", "ruleset preselected in the menu")
	fs.StringVar(&c.Series, "default-series", "kids", "card series preselected: kids, grownup or mix")
	fs.StringVar(&c.Scene, "default-scene", "", "scene preselected (empty = a surprise)")
	fs.StringVar(&c.View, "default-view", "2d", "2d or 3d")
	fs.StringVar(&c.Theme, "default-theme", "candy", "colour theme: candy, night, forest, mono or contrast")
	fs.IntVar(&c.DemoAfter, "demo-after", 90, "start the demo after this many idle `seconds` in the menu (0 = never)")
	fs.BoolVar(&c.Kiosk, "kiosk", false, "public screen: start in demo mode and return to it")
	fs.StringVar(&c.LogLevel, "log-level", "info", "debug, info, warn or error")
	fs.BoolVar(&c.LogJSON, "log-json", false, "log JSON lines")
	fs.BoolVar(&c.Sandbox, "sandbox", true, "confine the process after start (Linux)")
	fs.BoolVar(&c.SandboxStrict, "sandbox-strict", false, "refuse to run when a sandbox mechanism is missing")
	fs.BoolVar(&c.Landlock, "landlock", true, "sandbox: limit files and ports with Landlock")
	fs.BoolVar(&c.Seccomp, "seccomp", true, "sandbox: filter system calls")
	fs.BoolVar(&c.DropCaps, "drop-caps", true, "sandbox: give up all capabilities")
	fs.StringVar(&c.User, "user", "", "switch to this user after binding the port (when started as root)")
	fs.StringVar(&c.Group, "group", "", "switch to this group (default: the user's)")
	fs.BoolVar(&c.CheckConfig, "check-config", false, "check the configuration and exit")
	fs.BoolVar(&c.PrintConfig, "print-config", false, "print the resulting configuration as JSON and exit")
	fs.BoolVar(&c.Version, "version", false, "print the version and exit")
	return fs
}

// Load builds the configuration.
func Load(args []string, env func(string) string, out io.Writer) (*Config, error) {
	c := &Config{}
	fs := c.flags(out)
	c.fs = fs
	if err := fs.Parse(args); err != nil {
		return nil, err
	}
	if fs.NArg() > 0 {
		return nil, fmt.Errorf("unexpected argument %q", fs.Arg(0))
	}
	set := map[string]bool{}
	fs.Visit(func(f *flag.Flag) { set[f.Name] = true })
	if c.File == "" {
		c.File = env("NOMEMORY_CONFIG")
	}
	if c.File != "" {
		b, err := os.ReadFile(c.File)
		if err != nil {
			return nil, err
		}
		if err := c.apply(b, set); err != nil {
			return nil, fmt.Errorf("%s: %w", c.File, err)
		}
	}
	var envErr error
	fs.VisitAll(func(f *flag.Flag) {
		name := "NOMEMORY_" + strings.ToUpper(strings.ReplaceAll(f.Name, "-", "_"))
		if v := env(name); v != "" && !set[f.Name] && !slices.Contains(notInFile, f.Name) {
			if err := fs.Set(f.Name, v); err != nil {
				envErr = errors.Join(envErr, fmt.Errorf("%s: %w", name, err))
			}
		}
	})
	if envErr != nil {
		return nil, envErr
	}
	return c, c.validate()
}

func (c *Config) apply(b []byte, set map[string]bool) error {
	var m map[string]any
	dec := json.NewDecoder(strings.NewReader(string(b)))
	dec.UseNumber()
	if err := dec.Decode(&m); err != nil {
		return err
	}
	for k, v := range m {
		if strings.HasPrefix(k, "//") {
			continue // a comment
		}
		if c.fs.Lookup(k) == nil || slices.Contains(notInFile, k) {
			return fmt.Errorf("unknown setting %q", k)
		}
		if set[k] {
			continue // the command line wins
		}
		if l, ok := v.([]any); ok {
			var s []string
			for _, x := range l {
				s = append(s, fmt.Sprint(x))
			}
			v = strings.Join(s, ",")
		}
		if err := c.fs.Set(k, fmt.Sprint(v)); err != nil {
			return fmt.Errorf("%s: %w", k, err)
		}
	}
	return nil
}

func oneOf(name, v string, ok ...string) error {
	if slices.Contains(ok, v) {
		return nil
	}
	return fmt.Errorf("%s: %q is not one of %s", name, v, strings.Join(ok, ", "))
}

func (c *Config) validate() error {
	var errs []error
	add := func(e error) {
		if e != nil {
			errs = append(errs, e)
		}
	}
	for n, p := range map[string]int{"port": c.Port, "http-redirect-port": c.RedirectPort} {
		if p < 0 || p > 65535 {
			add(fmt.Errorf("%s: %d is not a port", n, p))
		}
	}
	if (c.TLSCert == "") != (c.TLSKey == "") {
		add(errors.New("tls-cert and tls-key belong together"))
	}
	if c.RedirectPort != 0 && c.TLSCert == "" {
		add(errors.New("http-redirect-port needs tls-cert and tls-key"))
	}
	if strings.ContainsAny(c.FrameAncestors, ";,\r\n") {
		add(errors.New("frame-ancestors: separate sources with spaces"))
	}
	for _, s := range strings.Split(c.TrustedProxies, ",") {
		if s = strings.TrimSpace(s); s == "" {
			continue
		}
		p, err := netip.ParsePrefix(s)
		if err != nil {
			a, err2 := netip.ParseAddr(s)
			if err2 != nil {
				add(fmt.Errorf("trusted-proxies: %w", err))
				continue
			}
			p = netip.PrefixFrom(a, a.BitLen())
		}
		c.Proxies = append(c.Proxies, p)
	}
	add(oneOf("default-lang", c.Lang, "", "en", "sv"))
	add(oneOf("default-difficulty", c.Difficulty, "supereasy", "easy", "normal", "hard", "superhard", "insane"))
	add(oneOf("default-ruleset", c.Ruleset, "classic", "polite", "triplets", "words", "twins", "restless", "lives", "sprint", "chaos"))
	add(oneOf("default-series", c.Series, "kids", "grownup", "mix"))
	add(oneOf("default-scene", c.Scene, "", "kindergarten", "garden", "livingroom", "cafe", "beach", "club", "lounge"))
	add(oneOf("default-view", c.View, "2d", "3d"))
	add(oneOf("default-theme", c.Theme, "candy", "night", "forest", "mono", "contrast"))
	add(oneOf("log-level", c.LogLevel, "debug", "info", "warn", "error"))
	if c.MaxRooms < 1 || c.MaxStreams < 1 || c.ScoresKept < 1 || c.ScoresKept > 100 {
		add(errors.New("max-rooms, max-streams and scores-kept (up to 100) must be positive"))
	}
	if c.RoomIdle < time.Minute {
		add(errors.New("room-idle: at least 1m"))
	}
	if c.TurnTime < 0 || c.TurnTime > 120 {
		add(errors.New("turn-time: 0 to 120"))
	}
	return errors.Join(errs...)
}

// JSON returns the configuration in the format of the file.
func (c *Config) JSON() []byte {
	m := map[string]any{}
	c.fs.VisitAll(func(f *flag.Flag) {
		if !slices.Contains(notInFile, f.Name) {
			m[f.Name] = f.Value.(flag.Getter).Get()
			if d, ok := m[f.Name].(time.Duration); ok {
				m[f.Name] = d.String()
			}
		}
	})
	b, _ := json.MarshalIndent(m, "", "  ")
	return append(b, '\n')
}
