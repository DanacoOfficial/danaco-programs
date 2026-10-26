---
skill: copy-podpowiedzi
danaco-id: danaco-id-1069
program: copy-podpowiedzi
plik: references/pytania-do-faq.md
temat: "Wybór pytań do FAQ z podpowiedzi, sposób odpowiadania i dane strukturalne FAQPage"
---

# Pytania do FAQ

Kiedy czytać ten plik: piszesz sekcję pytań i odpowiedzi na podstawie wyniku `copy-podpowiedzi`.

## Wybór pytań

1. Zacznij od listy z `scripts/pytania-i-intencje.py wynik.json --limit 30`.
2. Odrzuć rozwinięcia marek bez pytania („co ekspres do kawy saeco”), literówki i frazy bez sensu odpowiedzi.
3. Zostaw pytania, które klient zadaje przed zakupem lub po nim: koszt, czas, ryzyko, zgodność, obsługa. Łącz bliskoznaczne („odkamienić octem” i „odkamienić kwaskiem”) w jedno.
4. Zostaw 6–10 pytań. Dłuższa lista rozmywa stronę, a każda odpowiedź musi być prawdziwa i potwierdzona przez klienta.

## Odpowiedź

- Pierwsze zdanie jest samą odpowiedzią: „Tak — …”, „Nie, ponieważ …”, „Od 249 zł miesięcznie …”.
- Dalej 1–3 zdania z wyjaśnieniem i warunkami. Odpowiedź ma dać się zacytować bez reszty strony, bo wyszukiwarki i asystenci AI cytują fragmenty.
- Nie obiecuj tego, czego klient nie potwierdził. Pytania o zdrowie, finanse i prawo wymagają ostrożnych sformułowań i sprawdzenia pod kątem zasad reklamy.

## Dane strukturalne

Odpowiedzi możesz oznaczyć typem `FAQPage` w JSON-LD. Zgodność z treścią widoczną na stronie jest wymagana: oznaczaj tylko pytania, które faktycznie widać. Czy konkurencja używa `FAQPage`, sprawdzisz w polu `json_ld` programu `copy-konkurencja`.

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Czy ekspres do kawy można wziąć na firmę?",
      "acceptedAnswer": {"@type": "Answer", "text": "Tak, jeśli ekspres służy działalności. Sposób rozliczenia ustal z księgowym."}
    }
  ]
}
```

Odpowiedź w przykładzie jest ilustracją formatu: treść wpisuj zgodnie z instrukcją produktu klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-podpowiedzi` · danaco-id-1069 · plik `references/pytania-do-faq.md`
