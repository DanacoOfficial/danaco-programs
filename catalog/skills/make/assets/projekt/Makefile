# skill: make · danaco-id-0779 · program: make · plik: assets/projekt/Makefile
# Wzorzec: bezpieczna powłoka, cel domyślny help, katalog wyników jako wymaganie tylko kolejności.
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c
.DELETE_ON_ERROR:
.DEFAULT_GOAL := help

CC ?= cc
CFLAGS ?= -O2 -Wall -Isrc
ZRODLA := $(wildcard src/*.c)
OBIEKTY := $(patsubst src/%.c,build/%.o,$(ZRODLA))

.PHONY: help wszystko test czysc
help: ## lista celów
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

wszystko: build/program ## kompilacja programu

build/program: $(OBIEKTY)
	$(CC) $^ -o $@

build/%.o: src/%.c src/licz.h | build
	$(CC) $(CFLAGS) -c $< -o $@

build:
	mkdir -p $@

test: build/program ## uruchomienie i sprawdzenie wyniku
	./build/program | grep -q "2+3=5"
	@echo test-ok

czysc: ## usunięcie wyników
	rm -rf build

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
