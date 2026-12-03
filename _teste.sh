#!/usr/bin/env bash
# gera test.html (esqueleto + index.html) para testar fora do artifact
cd "$(dirname "$0")"
{ printf '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'; cat index.html; printf '\n</html>'; } > test.html
