#!/bin/sh
set -eu
cp "$1" bundle.zip
zip -q bundle.zip *.py index.html materials.csv README.md
GOOS=windows GOARCH=amd64 go build -trimpath -ldflags="-s -w" -o ../ElectricalEngineeringToolbox.exe launcher.go
