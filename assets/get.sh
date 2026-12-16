#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
download() {
    if [[ ! -s "$1" ]]; then
        curl --retry 3 -fLsS "$2" -o "$1.part"
        mv "$1.part" "$1"
    fi
}
download kokoro.onnx "$base/kokoro-v1.0.int8.onnx"
download voices.bin "$base/voices-v1.0.bin"
download font.ttf 'https://raw.githubusercontent.com/google/fonts/main/ofl/manrope/Manrope%5Bwght%5D.ttf'
sha256sum -c checksums
