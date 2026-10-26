#!/usr/bin/env python3
# skill: qwen3
# danaco-id: danaco-id-1278
# program: qwen3
# plik: scripts/czysta-odpowiedz.py
"""Czyści wyjście programu qwen3: czysta-odpowiedz.py [PLIK] (bez argumentu czyta stdin).

Usuwa blok <think>…</think> i znacznik końca [end of text], wypisuje samą odpowiedź.
Kod wyjścia: 0 — odpowiedź kompletna, 2 — brak znacznika końca (limit tokenów uciął odpowiedź),
3 — blok <think> nie został zamknięty (limit wyczerpany w rozumowaniu, odpowiedzi nie ma).
Opcja --myslenie wypisuje zamiast odpowiedzi samo rozumowanie.
"""
import re
import sys


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    tekst = open(argumenty[0], encoding="utf-8").read() if argumenty else sys.stdin.read()
    myslenie = re.search(r"<think>(.*?)</think>", tekst, re.S)
    if "<think>" in tekst and not myslenie:
        sys.stderr.write("blok <think> niezamkniety: zwieksz QWEN3_TOKENY\n")
        sys.exit(3)
    if "--myslenie" in sys.argv:
        print(myslenie.group(1).strip() if myslenie else "")
        return
    kompletna = "[end of text]" in tekst
    odpowiedz = re.sub(r"<think>.*?</think>", "", tekst, flags=re.S).replace("[end of text]", "").strip()
    print(odpowiedz)
    if not kompletna:
        sys.stderr.write("odpowiedz uciety limitem tokenow: zwieksz QWEN3_TOKENY\n")
        sys.exit(2)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qwen3` · danaco-id-1278 · plik `scripts/czysta-odpowiedz.py`
