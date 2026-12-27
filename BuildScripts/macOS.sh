#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
rustup target add aarch64-apple-darwin x86_64-apple-darwin
npm ci
npm run build
cd Source/Backend
cargo test --locked
export RUSTFLAGS="--remap-path-prefix=$HOME=/home/builder"
../../node_modules/.bin/tauri build --target universal-apple-darwin --bundles app,dmg
