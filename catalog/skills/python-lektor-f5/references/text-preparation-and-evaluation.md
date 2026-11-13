---
skill: python-lektor-f5
danaco-id: danaco-id-0523
program: python-lektor-f5
plik: references/text-preparation-and-evaluation.md
temat: "Przygotowanie tekstu do lektora F5 skryptem, dobór tempa i pauz do rodzaju nagrania, ocena nagrania miarami"
---

# Przygotowanie tekstu i ocena nagrania lektora

## Kiedy czytać ten plik

Sięgnij po ten plik, zanim wyślesz tekst do syntezy (synteza trwa 5–6 razy dłużej niż nagranie, więc błąd w tekście kosztuje
minuty) i po syntezie, gdy oceniasz plik miarami.

## Koncepcja nagrania

Lektor ma jedną funkcję: przekazać treść w określonym tonie. Zdecyduj przed syntezą:
1. **Rodzaj:** narracja (spokojnie, `--pauza` 0,6–0,8 s między akapitami), zapowiedź lub reklama (krócej, `--pauza` 0,3–0,4),
   e-learning (wolniej, `--speed` 0,8).
2. **Próbka stylu:** próbka patetyczna daje patetyczną narrację; dla czytania spokojnego użyj domyślnej próbki modelu.
3. **Długość zdań:** 10–20 słów; krótsze łączy skrypt.
4. **Test:** jedno zdanie z `--nfe 8`, ocena, potem całość z domyślnym `--nfe`.

Banały do ominięcia: ten sam tempo i pauza dla zapowiedzi i narracji, liczby cyframi, wysyłka całego tekstu bez próby jednego zdania.

## Skrypt przygotuj-tekst.py

```bash
python3 $SKILL_DIR/scripts/przygotuj-tekst.py tekst.txt akapity.txt
python-lektor-f5 $SKILL_DIR/scripts/lektor_f5.py --plik akapity.txt -o narracja.wav
```

Skrypt nie ma zależności (zwykły `python3`). Rozwija: liczby do 999 999 999 999 (odmiana tysięcy, milionów i miliardów),
kwoty „49,99 zł” na „czterdzieści dziewięć złotych dziewięćdziesiąt dziewięć groszy” z poprawną odmianą, telefony
cyfra po cyfrze w grupach po trzy, daty „20 września” na „dwudziestego września”, procenty, stopnie Celsjusza, ułamki
dziesiętne, skróty `ul.`, `tel.`, `np.`, `m.in.`, `itd.`, `tzn.`, `ok.`, `nr`. Dzieli na zdania i łączy zbyt krótkie (poniżej
6 słów) z sąsiednim, a wynik zapisuje jako jeden akapit w wierszu.

Czego nie rozwija i zgłasza na stderr w wierszu `nierozwiniete:`:
- skrót `godz.` (forma zależy od przypadku: „do godziny osiemnastej”);
- lata i liczebniki porządkowe poza datą (wpisz słownie: „dwa tysiące dwudziestego szóstego”);
- liczby w innych przypadkach niż mianownik („do dwunastu osób”): skrypt wpisze „dwanaście”, popraw ręcznie;
- symbole i znaki spoza liter (`&`, `@`, `#`, `/`).

Zawsze przeczytaj wynik przed syntezą: skrypt podaje formę mianownika dla liczb poza datami i kwotami.

## Ocena nagrania

`bash $SKILL_DIR/scripts/ocena-dzwieku.sh narracja.wav mowa` mierzy długość, szczyt, RMS, przesterowanie, przesunięcie DC oraz ciszę na początku
i końcu, z progami dla mowy (RMS od −30 do −16 dBFS, cisza na początku do 0,4 s, na końcu do 1 s, szczyt poniżej −1 dBFS). Plik
syntezy ma zwykle −18,5 LUFS i tło około −93 dBFS, więc uwagi o poziomie oznaczają zwykle awarię lub zmiany po syntezie.
Miary nie wykryją gubienia słów: słuchaj ASR (`references/verification-and-comparison.md`).

| Uwaga skryptu | Przyczyna i poprawka |
|---|---|
| RMS poniżej progu | bardzo krótki lub pusty wynik; sprawdź tekst i `--speed` |
| cisza na początku powyżej 0,4 s | próbka z długą ciszą na początku; przytnij próbkę `sox próbka.wav p.wav silence 1 0.05 0.3%` |
| cisza na końcu powyżej 1 s | zmniejsz pauzę albo przytnij `sox ... reverse silence 1 0.1 0.3% reverse` |
| szczyt powyżej −1 dBFS | `sox in out gain -n -3` przed konwersją do MP3 lub Opus |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-f5` · danaco-id-0523 · plik `references/text-preparation-and-evaluation.md`
