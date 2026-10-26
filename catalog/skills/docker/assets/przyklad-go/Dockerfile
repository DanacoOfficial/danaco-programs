# skill: docker
# danaco-id: danaco-id-1211
# program: docker
# plik: assets/przyklad-go/Dockerfile
# Wieloetapowy obraz usługi w Go: etap budowy, etap użytkownika, końcowy scratch (ok. 9 MB, jeden plik wykonywalny).
# Wersję golang podbijaj do najnowszej łatki: podatności stdlib trafiają do binarium (trivy: gobinary).
FROM golang:1.25-alpine AS budowa
WORKDIR /src
COPY go.mod ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /usluga .

FROM alpine:3.22 AS uzytkownik
RUN adduser -D -H -u 10001 usluga

FROM scratch
COPY --from=uzytkownik /etc/passwd /etc/passwd
COPY --from=budowa /usluga /usluga
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=2s --retries=3 CMD ["/usluga", "zdrowie"]
ENTRYPOINT ["/usluga"]

# Skill `docker` · danaco-id-1211 · plik `assets/przyklad-go/Dockerfile`

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `docker` · danaco-id-1211 · plik `assets/przyklad-go/Dockerfile`
