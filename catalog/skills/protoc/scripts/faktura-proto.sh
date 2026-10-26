#!/bin/sh
# skill: protoc
# danaco-id: danaco-id-0823
# program: protoc
# plik: scripts/faktura-proto.sh
# Plik faktura.proto w bieżącym katalogu: wiadomość Faktura z typem well-known Timestamp
# i usługa FakturyService; podstawa przepisów generowania, kodowania i deskryptora.
set -eu
cat > faktura.proto <<'PROTO'
syntax = "proto3";

package faktury.v1;

import "google/protobuf/timestamp.proto";

message Faktura {
  string numer = 1;
  int64 kwota_groszy = 2;
  string waluta = 3;
  google.protobuf.Timestamp wystawiona = 4;
}

service FakturyService {
  rpc Pobierz(Faktura) returns (Faktura);
}
PROTO
echo "utworzono faktura.proto"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `protoc` · danaco-id-0823 · plik `scripts/faktura-proto.sh`
