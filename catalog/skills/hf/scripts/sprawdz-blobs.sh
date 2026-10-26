#!/usr/bin/env bash
# skill: hf
# danaco-id: danaco-id-0037
# program: hf
# plik: scripts/sprawdz-blobs.sh
# Sprawdzenie integralności repozytorium w cache Hugging Face BEZ sieci.
# Nazwa pliku w blobs/ to jego skrót: 64 znaki = sha256 (pliki LFS, wagi), 40 znaków = git sha1
# (małe pliki tekstowe). Użycie: sprawdz-blobs.sh /danaco-nexus/danaco-cache/models/huggingface/hub/models--ORG--NAZWA
set -u
kat="${1:?podaj katalog models--ORG--NAZWA}"; zle=0; ok=0
for b in "$kat"/blobs/*; do
  [ -f "$b" ] || continue
  n=$(basename "$b"); s=$(stat -c %s "$b")
  case "$n" in *.incomplete) echo "NIEDOKOŃCZONY $n ($s B)"; zle=$((zle+1)); continue;; esac
  if [ ${#n} -eq 64 ]; then h=$(sha256sum "$b" | cut -c1-64)
  else h=$( (printf 'blob %d\0' "$s"; cat "$b") | sha1sum | cut -c1-40); fi
  if [ "$h" = "$n" ]; then ok=$((ok+1)); else echo "USZKODZONY $n ($s B)"; zle=$((zle+1)); fi
done
# dowiązania w snapshots/ wskazujące na nieistniejące bloby
while IFS= read -r l; do echo "ZERWANE DOWIĄZANIE $l"; zle=$((zle+1)); done < <(find "$kat"/snapshots -xtype l 2>/dev/null)
echo "poprawnych: $ok, problemów: $zle"; [ $zle -eq 0 ]
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hf` · danaco-id-0037 · plik `scripts/sprawdz-blobs.sh`
