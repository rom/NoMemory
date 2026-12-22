// Package web holds the browser client, embedded in the server binary.
package web

import "embed"

// FS is the web root.
//
//go:embed index.html manifest.webmanifest css js vendor assets
var FS embed.FS
