#!/usr/bin/env bash
# Builds the two files of this folder that Stack Analyzer ships: SCALIBR's lockfile readers as WebAssembly, and the
# licences of the Go modules linked into them. The workflow runs it, with the Go version of go.mod.
set -euo pipefail
cd "$(dirname "$0")"
export GOOS=wasip1 GOARCH=wasm CGO_ENABLED=0

# Without the paths, the build id and the commit of the machine that builds it, the same sources give the same bytes.
go build -buildmode=c-shared -trimpath -buildvcs=false -ldflags='-s -w -buildid=' -o readers.wasm .
gzip -9nf readers.wasm

shopt -s nullglob nocaseglob
{
  printf '== The Go standard library\n\n'
  cat "$(go env GOROOT)/LICENSE"
  go list -deps -f '{{with .Module}}{{if not .Main}}{{.Path}} {{.Version}} {{.Dir}}{{end}}{{end}}' . | sort -u |
    while read -r path version folder; do
      texts=("$folder"/{licen[cs]e,copying,notice}*)
      ((${#texts[@]})) || { echo "$path $version has no licence" >&2; exit 1; }
      printf '\n== %s %s\n\n' "$path" "$version"
      cat "${texts[@]}"
    done
} >LICENSES.txt
