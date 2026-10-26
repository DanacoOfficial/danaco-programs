#!/usr/bin/env bash
# skill: kubectl
# danaco-id: danaco-id-0292
# program: kubectl
# plik: scripts/klaster-prob.sh
# Jednorazowy klaster kind (podman) z własnym plikiem kubeconfig w bieżącym katalogu.
# Użycie: klaster-prob.sh start NAZWA | stop NAZWA
# Po starcie: export KUBECONFIG="$PWD/kubeconfig-NAZWA"
set -euo pipefail
akcja="${1:?podaj start albo stop}"
nazwa="${2:?podaj nazwę klastra (małe litery, cyfry, myślniki)}"
kc="$PWD/kubeconfig-$nazwa"
case "$akcja" in
  start)
    nice -n 10 kind create cluster --name "$nazwa" --kubeconfig "$kc" --wait 120s > "kind-$nazwa.log" 2>&1 \
      || { tail -5 "kind-$nazwa.log" >&2; exit 1; }
    KUBECONFIG="$kc" kubectl wait --for=condition=Ready node --all --timeout=120s > /dev/null
    echo "klaster $nazwa gotowy, kubeconfig: $kc"
    ;;
  stop)
    kind delete cluster --name "$nazwa" --kubeconfig "$kc" > /dev/null 2>&1
    echo "klaster $nazwa usunięty"
    ;;
  *) echo "nieznana akcja: $akcja (start albo stop)" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kubectl` · danaco-id-0292 · plik `scripts/klaster-prob.sh`
