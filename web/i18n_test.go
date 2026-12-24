package web

import (
	"io/fs"
	"os/exec"
	"regexp"
	"slices"
	"strings"
	"testing"
)

// Every text in js/i18n.js is a pair of English and Swedish with the same
// placeholders, and every key the client asks for exists.
func TestTexts(t *testing.T) {
	b, err := FS.ReadFile("js/i18n.js")
	if err != nil {
		t.Fatal(err)
	}
	_, table, _ := strings.Cut(string(b), "const T = {")
	table, _, _ = strings.Cut(table, "\n};")
	str := `('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")`
	pair := regexp.MustCompile(`(\w+): \[` + str + `, ` + str + `\]`)
	hole := regexp.MustCompile(`\{\w+\}`)
	texts := map[string]bool{}
	for _, m := range pair.FindAllStringSubmatch(table, -1) {
		texts[m[1]] = true
		en, sv := hole.FindAllString(m[2], -1), hole.FindAllString(m[3], -1)
		slices.Sort(en)
		slices.Sort(sv)
		if len(m[3]) <= 2 || !slices.Equal(en, sv) {
			t.Errorf("%s: %s and %s do not match", m[1], m[2], m[3])
		}
	}
	if n := strings.Count(table, ": ["); n != len(texts) {
		t.Errorf("%d texts, but %d pairs", n, len(texts))
	}
	used := regexp.MustCompile(`(?:^|[^\w.$])t\('(\w+)'[,)]`)
	files, _ := fs.Glob(FS, "js/*.js")
	for _, f := range files {
		b, _ := FS.ReadFile(f)
		for _, m := range used.FindAllStringSubmatch(string(b), -1) {
			if !texts[m[1]] {
				t.Errorf("%s: no text for %s", f, m[1])
			}
		}
	}
}

// The language to start in: saved choice, browser, server, English.
func TestLanguageOrder(t *testing.T) {
	node, err := exec.LookPath("node")
	if err != nil {
		t.Skip("node not installed")
	}
	out, err := exec.Command(node, "--input-type=module", "-e", `
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
const { firstLanguage } = await import(pathToFileURL('js/i18n.js'));
assert.equal(firstLanguage('en', 'sv', ['sv-SE']), 'en');
assert.equal(firstLanguage('', 'en', ['fi', 'sv-SE', 'en']), 'sv');
assert.equal(firstLanguage('', 'sv', ['en-GB', 'sv']), 'en');
assert.equal(firstLanguage('', 'sv', ['fi', 'fr']), 'sv');
assert.equal(firstLanguage('', undefined, ['fi']), 'en');
`).CombinedOutput()
	if err != nil {
		t.Errorf("%v\n%s", err, out)
	}
}
