#!/usr/bin/env bash
# skill: podman
# danaco-id: danaco-id-0318
# program: podman
# plik: scripts/pod-kube-proba.sh
# Pod z usługą HTTP, eksport do YAML Kubernetes, usunięcie i odtworzenie z YAML.
# Wynik: YAML w ./pod.yaml i treść strony pobrana z odtworzonego poda.
set -euo pipefail
pod=proba-pod-$$
podman pod create --name "$pod" -p 127.0.0.1::8080 > /dev/null
podman run -d --pod "$pod" --name "$pod-web" docker.io/library/busybox:1.37 \
  sh -c 'mkdir -p /w && echo z-poda > /w/index.html && httpd -f -p 8080 -h /w' > /dev/null
podman kube generate "$pod" > pod.yaml
podman pod rm -f -t 0 "$pod" > /dev/null
grep -m1 '^kind:' pod.yaml
podman kube play pod.yaml > /dev/null
sleep 1
port=$(awk '/hostPort:/ {print $2; exit}' pod.yaml)
curl -s "http://127.0.0.1:$port/"
podman kube down pod.yaml > /dev/null
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `podman` · danaco-id-0318 · plik `scripts/pod-kube-proba.sh`
