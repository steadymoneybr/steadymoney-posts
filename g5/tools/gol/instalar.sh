#!/bin/bash
# Prepara a máquina para o gol no palito: bibliotecas, voz Kokoro, transcritor e fontes. Sem chave e sem conta.
# Tudo fica em ~/.g5gol, fora do repositório. Pode rodar de novo: só baixa o que falta.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; B="$HOME/.g5gol"; mkdir -p "$B" "$HOME/.fonts"; cd "$B"
pega() { # url arquivo sha256
  [ -f "$2" ] && echo "$3  $2" | sha256sum -c --status && return 0
  for i in 1 2 3; do curl -sSfL --retry 3 -o "$2.tmp" "$1" && echo "$3  $2.tmp" | sha256sum -c --status && mv "$2.tmp" "$2" && return 0; sleep 3; done
  echo "ERRO: não consegui baixar $2"; return 1; }
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
pega $K/kokoro-v1.0.onnx kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5 &
pega $K/voices-v1.0.bin voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d &
( [ -f whisper/small-tokens.txt ] || { pega https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 w.tar.bz2 486a46afbb7ba798507190ffe02fea2dd726049af212e774537efac6afb210a6 && mkdir -p whisper.tmp && tar xjf w.tar.bz2 -C whisper.tmp --strip-components=1 --wildcards '*small-*.int8.onnx' '*small-tokens.txt' && mv whisper.tmp whisper && rm w.tar.bz2; } || echo "AVISO: sem transcritor; o vídeo sai, mas a voz não é conferida" ) &
[ -x venv/bin/python ] || python3 -m venv venv
venv/bin/pip -q install --disable-pip-version-check kokoro-onnx==0.7.0 sherpa-onnx==2.0.4 soundfile numpy pillow pycairo fonttools brotli
venv/bin/python - "$AQUI/../../fonts" <<'P'
import sys,os
from fontTools.ttLib import TTFont
for w in (600,800,900):
    f=TTFont(f'{sys.argv[1]}/barlow-condensed-latin-{w}-normal.woff2'); f.flavor=None; f.save(os.path.expanduser(f'~/.fonts/bc{w}.ttf'))
P
fc-cache -f
wait
[ -f kokoro-v1.0.onnx ] && [ -f voices-v1.0.bin ] && echo "pronto: gol no palito instalado"
