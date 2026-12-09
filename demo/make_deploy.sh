#!/bin/sh
# Assemble demo/deploy/ — the exact directory to publish as a static
# site (GitHub Pages or any static host). Self-contained: vendored
# Relate WASM engine, no CDN, no build step, works from any subpath
# because every reference is relative.
set -e
cd "$(dirname "$0")"
rm -rf deploy
mkdir -p deploy
cp index.html app.js style.css world.cypher real_world.cypher memory.rl shot-kill.jpg shot-resurrect.jpg shot-poison.jpg shot-time.jpg deploy/
cp -r vendor deploy/vendor
echo "deploy/ assembled: $(find deploy -type f | wc -l) files, $(du -sh deploy | cut -f1)"
