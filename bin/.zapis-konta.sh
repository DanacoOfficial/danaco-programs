# Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved.
# Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl
# https://github.com/DanacoOfficial | support@danaco-group.pl
# shellcheck shell=sh
# /danaco-nexus/danaco-programs/bin/.zapis-konta.sh - wczytywany (.) przez nakladki bin/, ktore zapisuja dane programu poza domem.
# Ustala DANACO_KONTO: katalog zapisu konta. Zwykle /danaco-nexus/danaco-cache/accounts/<konto>; gdy go nie ma albo jest tylko
# do odczytu (piaskownica run_program Nexusa montuje /danaco-nexus/danaco-cache read-only, terminal modulu Kod nie montuje go
# wcale), zapis idzie do katalogu domowego procesu (w piaskownicy: katalog zadania). Tak samo wspolne pamieci
# podreczne (npm, Maven, Gradle, pnpm, Bazelisk): gdy wspolny katalog nie przyjmuje zapisu, nakladka dostaje
# prywatny, a tam, gdzie program to umie, wspolny zostaje zrodlem tylko do odczytu.
# Opis: /danaco-nexus/danaco-programs/README.md, rozdz. „Zapis przy pracy”.
_dz_zapisywalny() { [ -d "$1" ] && [ -w "$1" ]; }
DANACO_KONTO="/danaco-nexus/danaco-cache/accounts/$(id -un)"
if ! _dz_zapisywalny "$DANACO_KONTO"; then
  _dz_baza="${XDG_CACHE_HOME:-}"
  case "$_dz_baza" in ''|/danaco-nexus/danaco-cache/*) _dz_baza="${HOME:-/tmp}/.cache";; esac
  DANACO_KONTO="$_dz_baza/danaco-konto"
  mkdir -p "$DANACO_KONTO" 2>/dev/null || { DANACO_KONTO="${TMPDIR:-/tmp}/danaco-konto-$(id -un)"; mkdir -p "$DANACO_KONTO" 2>/dev/null; }
  case "${XDG_CACHE_HOME:-}" in /danaco-nexus/danaco-cache/*) XDG_CACHE_HOME="$DANACO_KONTO/xdg"; export XDG_CACHE_HOME;; esac
  case "${XDG_DATA_HOME:-}" in /danaco-nexus/danaco-cache/*) XDG_DATA_HOME="$DANACO_KONTO/local/share"; export XDG_DATA_HOME;; esac
  case "${XDG_STATE_HOME:-}" in /danaco-nexus/danaco-cache/*) XDG_STATE_HOME="$DANACO_KONTO/local/state"; export XDG_STATE_HOME;; esac
fi
export DANACO_KONTO
# npm (npm, npx, storybook, shadcn, evidence-nowy, starlight-nowy): pamiec npm.
_dz_c="${npm_config_cache:-${NPM_CONFIG_CACHE:-/danaco-nexus/danaco-cache/packages/npm}}"
_dz_zapisywalny "$_dz_c" || { npm_config_cache="$DANACO_KONTO/npm"; NPM_CONFIG_CACHE="$npm_config_cache"; export npm_config_cache NPM_CONFIG_CACHE; }
# pnpm: magazyn pakietow i metadane. /danaco-nexus/danaco-programs jest tylko do odczytu (zasada wlasciciela 2026-10-02),
# wiec magazyn wskazany w programach (dawny zasoby/pnpm/store) zawsze zastepuje magazyn konta.
case "${PNPM_CONFIG_STORE_DIR:-}" in ''|/danaco-nexus/danaco-programs/*) PNPM_CONFIG_STORE_DIR="$DANACO_KONTO/pnpm/store";; esac
_dz_zapisywalny "$PNPM_CONFIG_STORE_DIR" || mkdir -p "$PNPM_CONFIG_STORE_DIR" 2>/dev/null || PNPM_CONFIG_STORE_DIR="$DANACO_KONTO/pnpm/store"
export PNPM_CONFIG_STORE_DIR
_dz_c="${PNPM_CONFIG_CACHE_DIR:-/danaco-nexus/danaco-cache/packages/pnpm-metadata}"
_dz_zapisywalny "$_dz_c" || { PNPM_CONFIG_CACHE_DIR="$DANACO_KONTO/pnpm/cache"; export PNPM_CONFIG_CACHE_DIR; }
# Maven: prywatne repozytorium lokalne, wspolne /danaco-nexus/danaco-cache/packages/maven jako ogon tylko do odczytu (Maven >= 3.9).
case "${MAVEN_OPTS:-}" in
  ''|*/danaco-nexus/danaco-cache/maven*|*/danaco-nexus/danaco-cache/packages/maven*) _dz_zapisywalny /danaco-nexus/danaco-cache/packages/maven || { MAVEN_OPTS="-Dmaven.repo.local=$DANACO_KONTO/maven -Dmaven.repo.local.tail=/danaco-nexus/danaco-cache/packages/maven"; export MAVEN_OPTS; };;
esac
# Gradle: GRADLE_USER_HOME zawsze na konto (rejestr demonow Gradle ma prawa 0700 wlasciciela, wspolny
# katalog nie dziala dla drugiego konta); wspolne zaleznosci jako GRADLE_RO_DEP_CACHE.
case "${GRADLE_USER_HOME:-}" in ''|/danaco-nexus/danaco-cache/gradle|/danaco-nexus/danaco-cache/packages/gradle) GRADLE_USER_HOME="$DANACO_KONTO/gradle"; export GRADLE_USER_HOME;; esac
_dz_zapisywalny "$GRADLE_USER_HOME" || mkdir -p "$GRADLE_USER_HOME" 2>/dev/null || { GRADLE_USER_HOME="$DANACO_KONTO/gradle"; export GRADLE_USER_HOME; }
[ -n "${GRADLE_RO_DEP_CACHE:-}" ] || { [ -d /danaco-nexus/danaco-cache/packages/gradle/caches/modules-2 ] && GRADLE_RO_DEP_CACHE=/danaco-nexus/danaco-cache/packages/gradle/caches && export GRADLE_RO_DEP_CACHE; }
# Rust: CARGO_HOME (rejestr crates, git, advisory-db, cargo install) zawsze poza programami; lancuch narzedzi
# (RUSTUP_HOME, proxy w kod/rust/cargo/bin) zostaje w programach tylko do odczytu (2026-10-02).
case "${CARGO_HOME:-}" in ''|/danaco-nexus/danaco-programs/*) CARGO_HOME="$DANACO_KONTO/cargo"; export CARGO_HOME;; esac
# Bazelisk: pobrane wersje Bazela.
_dz_c="${BAZELISK_HOME:-/danaco-nexus/danaco-cache/build/bazelisk}"
_dz_zapisywalny "$_dz_c" || { BAZELISK_HOME="$DANACO_KONTO/bazelisk"; export BAZELISK_HOME; }
unset _dz_c _dz_baza
