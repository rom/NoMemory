#!/usr/bin/env bash
# Refreshes web/vendor (three.js, Preact, htm, fonts) from npm. Only needed to
# update the versions: the results are checked in, the game builds without npm.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out=$root/web/vendor
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
npm init -y >/dev/null
npm install --silent --no-audit --no-fund three@0.188.0 preact@10 htm@3 esbuild@0.25 \
  @fontsource-variable/fredoka@5 @fontsource-variable/nunito@5
cat > three-entry.js <<'JS'
export * from 'three';
export { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
JS
npx esbuild three-entry.js --bundle --minify --format=esm --legal-comments=inline --outfile=three.js --log-level=warning
rm -rf "$out"; mkdir -p "$out/fonts"
cp three.js "$out/three.js"
cp node_modules/htm/preact/standalone.module.js "$out/preact-htm.js"
for f in fredoka nunito; do
  cp "node_modules/@fontsource-variable/$f/files/$f-latin-wght-normal.woff2" "$out/fonts/$f.woff2"
  cp "node_modules/@fontsource-variable/$f/LICENSE" "$out/fonts/LICENSE-$f"
done
for p in three preact htm; do cp "node_modules/$p/LICENSE" "$out/LICENSE-$p"; done
ls -la "$out"
