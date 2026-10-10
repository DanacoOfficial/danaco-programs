#!/bin/sh
# skill: buf
# danaco-id: danaco-id-0645
# program: buf
# plik: scripts/modul-faktury.sh
# Moduł buf w bieżącym katalogu: buf.yaml v2 (lint STANDARD, breaking WIRE_JSON) i proto/faktury/v1
# z usługą FakturyService zgodną z regułami STANDARD.
set -eu
mkdir -p proto/faktury/v1
cat > buf.yaml <<'YAML'
version: v2
modules:
  - path: proto
lint:
  use: [STANDARD]
breaking:
  use: [WIRE_JSON]
YAML
cat > proto/faktury/v1/faktury.proto <<'PROTO'
syntax = "proto3";

package faktury.v1;

message Faktura {
  string numer = 1;
  int64 kwota_groszy = 2;
  string waluta = 3;
}

message PobierzFaktureRequest {
  string numer = 1;
}

message PobierzFaktureResponse {
  Faktura faktura = 1;
}

service FakturyService {
  rpc PobierzFakture(PobierzFaktureRequest) returns (PobierzFaktureResponse);
}
PROTO
echo "utworzono buf.yaml i proto/faktury/v1/faktury.proto"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `buf` · danaco-id-0645 · plik `scripts/modul-faktury.sh`
