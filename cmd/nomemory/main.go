// Command nomemory serves the game NoMemory.
package main

import (
	"context"
	"crypto/tls"
	"errors"
	"flag"
	"fmt"
	"io/fs"
	"log/slog"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"strconv"
	"strings"
	"sync/atomic"
	"syscall"
	"time"

	"github.com/rom/nomemory/internal/config"
	"github.com/rom/nomemory/internal/sandbox"
	"github.com/rom/nomemory/internal/server"
	"github.com/rom/nomemory/web"
)

func main() {
	if err := run(); err != nil {
		if errors.Is(err, flag.ErrHelp) {
			return
		}
		fmt.Fprintln(os.Stderr, "nomemory:", err)
		os.Exit(1)
	}
}

func run() error {
	cfg, err := config.Load(os.Args[1:], os.Getenv, os.Stderr)
	if err != nil {
		return err
	}
	switch {
	case cfg.Version:
		fmt.Println("nomemory", server.Version)
		return nil
	case cfg.PrintConfig:
		_, err := os.Stdout.Write(cfg.JSON())
		return err
	}
	var level slog.Level
	_ = level.UnmarshalText([]byte(cfg.LogLevel))
	var h slog.Handler = slog.NewTextHandler(os.Stderr, &slog.HandlerOptions{Level: level})
	if cfg.LogJSON {
		h = slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{Level: level})
	}
	log := slog.New(h)

	var cert atomic.Pointer[tls.Certificate]
	loadCert := func() error {
		c, err := tls.LoadX509KeyPair(cfg.TLSCert, cfg.TLSKey)
		if err == nil {
			cert.Store(&c)
		}
		return err
	}
	if cfg.TLSCert != "" {
		if err := loadCert(); err != nil {
			return fmt.Errorf("certificate: %w", err)
		}
	}
	if cfg.CheckConfig {
		fmt.Println("configuration ok")
		return nil
	}

	var files fs.FS = web.FS
	if cfg.WebDir != "" {
		files = os.DirFS(cfg.WebDir)
	}
	if cfg.DataDir != "" {
		if cfg.DataDir, err = filepath.Abs(cfg.DataDir); err != nil {
			return err
		}
		// created while still privileged, handed over before the user switch
		if err := os.MkdirAll(cfg.DataDir, 0o700); err != nil {
			return err
		}
		if cfg.User != "" && os.Geteuid() == 0 {
			if err := sandbox.Own(cfg.DataDir, cfg.User, cfg.Group); err != nil {
				return err
			}
		}
	}
	ln, err := net.Listen("tcp", net.JoinHostPort(strings.Trim(cfg.Listen, "[]"), strconv.Itoa(cfg.Port)))
	if err != nil {
		return err
	}
	port := ln.Addr().(*net.TCPAddr).Port
	ports := []int{port}
	var redirect net.Listener
	if cfg.RedirectPort != 0 {
		if redirect, err = net.Listen("tcp", net.JoinHostPort(strings.Trim(cfg.Listen, "[]"), strconv.Itoa(cfg.RedirectPort))); err != nil {
			return err
		}
		ports = append(ports, cfg.RedirectPort)
	}

	if cfg.Sandbox {
		opt := sandbox.Options{User: cfg.User, Group: cfg.Group, NoNewPrivs: true, Landlock: cfg.Landlock, Seccomp: cfg.Seccomp, DropCaps: cfg.DropCaps,
			ReadWrite: []string{cfg.DataDir}, BindPorts: ports, Strict: cfg.SandboxStrict, Log: log,
			ReadOnly: []string{cfg.WebDir, cfg.ACMEWebroot, "/etc/localtime", "/usr/share/zoneinfo"}}
		for _, f := range []string{cfg.TLSCert, cfg.TLSKey} {
			if f != "" { // the directory: renewals replace the file
				opt.ReadOnly = append(opt.ReadOnly, filepath.Dir(f))
				if real, err := filepath.EvalSymlinks(f); err == nil { // Let's Encrypt live/ -> archive/
					opt.ReadOnly = append(opt.ReadOnly, filepath.Dir(real))
				}
			}
		}
		rep, err := sandbox.Apply(opt)
		if err != nil {
			return fmt.Errorf("sandbox: %w", err)
		}
		log.Info("sandbox", "landlock_abi", rep.LandlockABI, "seccomp", rep.Seccomp, "caps_dropped", rep.CapsDropped, "no_new_privs", rep.NoNewPrivs, "user_switched", rep.UserSwitched)
	} else if cfg.User != "" {
		return errors.New("user needs the sandbox to be on")
	}

	srv, err := server.New(cfg, files, log)
	if err != nil {
		return err
	}
	defer srv.Close()
	hs := &http.Server{Handler: srv.Handler(), ReadHeaderTimeout: 10 * time.Second, ReadTimeout: 30 * time.Second, IdleTimeout: 2 * time.Minute, MaxHeaderBytes: 32 << 10,
		ErrorLog: slog.NewLogLogger(h, slog.LevelDebug)}
	errs := make(chan error, 2)
	scheme := "http"
	if cfg.TLSCert != "" {
		scheme = "https"
		hs.TLSConfig = &tls.Config{MinVersion: tls.VersionTLS12, NextProtos: []string{"h2", "http/1.1"},
			GetCertificate: func(*tls.ClientHelloInfo) (*tls.Certificate, error) { return cert.Load(), nil }}
		go func() { errs <- hs.ServeTLS(ln, "", "") }()
	} else {
		go func() { errs <- hs.Serve(ln) }()
	}
	if redirect != nil {
		rs := &http.Server{Handler: redirector(cfg.ACMEWebroot, port), ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 10 * time.Second, WriteTimeout: 10 * time.Second, MaxHeaderBytes: 8 << 10}
		go func() { errs <- rs.Serve(redirect) }()
		defer rs.Close()
	}
	log.Info("NoMemory is ready", "url", fmt.Sprintf("%s://%s", scheme, printable(ln.Addr().(*net.TCPAddr))), "version", server.Version)

	sig := make(chan os.Signal, 1)
	signal.Notify(sig, os.Interrupt, syscall.SIGTERM, syscall.SIGHUP)
	for {
		select {
		case err := <-errs:
			return err
		case s := <-sig:
			if s == syscall.SIGHUP {
				if cfg.TLSCert == "" {
					continue
				}
				if err := loadCert(); err != nil {
					log.Error("certificate not reloaded, keeping the old one", "err", err)
				} else {
					log.Info("certificate reloaded")
				}
				continue
			}
			log.Info("shutting down")
			srv.Close() // ends the event streams
			ctx, cancel := context.WithTimeout(context.Background(), cfg.ShutdownFor)
			defer cancel()
			if err := hs.Shutdown(ctx); err != nil {
				return hs.Close()
			}
			return nil
		}
	}
}

func printable(a *net.TCPAddr) string {
	host := a.IP.String()
	if a.IP.IsUnspecified() {
		host = "localhost"
	}
	return net.JoinHostPort(host, strconv.Itoa(a.Port))
}

// redirector answers Let's Encrypt challenges and sends everything else to HTTPS.
func redirector(webroot string, port int) http.Handler {
	mux := http.NewServeMux()
	if webroot != "" {
		mux.Handle("GET /.well-known/acme-challenge/", http.FileServerFS(filesOnly{os.DirFS(webroot)}))
	}
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		host := r.Host
		if h, _, err := net.SplitHostPort(host); err == nil {
			host = h
		}
		host = strings.Trim(host, "[]")
		if host == "" || strings.ContainsAny(host, "/\\@") {
			http.Error(w, "bad host", http.StatusBadRequest)
			return
		}
		if port != 443 {
			host = net.JoinHostPort(host, strconv.Itoa(port))
		} else if strings.Contains(host, ":") {
			host = "[" + host + "]"
		}
		http.Redirect(w, r, "https://"+host+r.URL.RequestURI(), http.StatusPermanentRedirect)
	})
	return mux
}

// filesOnly hides directory listings.
type filesOnly struct{ fs.FS }

func (f filesOnly) Open(name string) (fs.File, error) {
	file, err := f.FS.Open(name)
	if err != nil {
		return nil, err
	}
	if st, err := file.Stat(); err != nil || st.IsDir() {
		_ = file.Close()
		return nil, fs.ErrNotExist
	}
	return file, nil
}
