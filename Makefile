# NoMemory build helpers. 'make build' is all that is needed to play.
VERSION ?= $(shell git describe --tags --always --dirty 2>/dev/null || echo dev)
BIN     := bin/nomemory
LDFLAGS := -s -w -X github.com/rom/nomemory/internal/server.Version=$(VERSION)

# CGO must be off: the sandbox confines all threads, which Go only supports in
# cgo-free binaries. The result is one static file with everything in it.
export CGO_ENABLED = 0

.PHONY: all build run test race vet certs vendor art install uninstall clean
all: build

build:
	go build -trimpath -buildvcs=false -ldflags '$(LDFLAGS)' -o $(BIN) ./cmd/nomemory

# make run PORT=9000   (files are read from web/, so a reload shows changes)
PORT ?= 8080
run: build
	$(BIN) -port $(PORT) -web-dir web -log-level debug

test: vet
	go test ./...
race:
	CGO_ENABLED=1 go test -race ./internal/game ./internal/server
vet:
	go vet ./...
	GOOS=darwin GOARCH=arm64 go vet ./...

certs:
	scripts/gen-selfsigned.sh
vendor:
	scripts/vendor.sh

# Renders all pictures, models and films again (hours; needs Blender's Python
# module "bpy", ImageMagick, ffmpeg and gltfpack, see docs/DESIGN.md).
PYTHON ?= python3
art:
	$(PYTHON) art/render_cards.py -s 24
	$(PYTHON) art/catalog.py
	$(PYTHON) art/render_actors.py
	$(PYTHON) art/scenes.py -s 14 -r 2560 -p 3072
	$(PYTHON) art/render_films.py

install: build
	sudo scripts/install.sh -b $(BIN)
uninstall:
	sudo scripts/install.sh --uninstall
clean:
	rm -rf bin
