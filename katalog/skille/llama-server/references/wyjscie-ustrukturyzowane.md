---
skill: llama-server
danaco-id: danaco-id-0040
program: llama-server
plik: references/wyjscie-ustrukturyzowane.md
temat: "Wyjście ustrukturyzowane: schemat JSON, gramatyka GBNF, pułapka błędu 400"
---

# Wyjście ustrukturyzowane

Kiedy czytać ten plik: gdy odpowiedź modelu ma trafić do kodu (JSON, lista kategorii, liczba), a nie do człowieka.

## Dlaczego

Bez ograniczenia model może dopisać wstęp, uciąć klamrę, zmienić nazwę pola albo oddać datę w innym formacie.
Zmierzone: przy jasnej instrukcji i `temperature` 0 oba modele oddały poprawny JSON w 4 z 4 prób bez schematu, więc
awaria jest rzadka, ale w partii tysięcy dokumentów rzadkie znaczy kilka sztuk. Ograniczenie samplera (gramatyka) pozwala mu wybrać tylko token, który mieści się w gramatyce, więc wynik **zawsze**
się parsuje. Gramatyka nie poprawia treści: pole `netto` będzie liczbą, ale niekoniecznie właściwą.

## Dwie drogi

| Droga | Kiedy | Jak |
|---|---|---|
| schemat JSON (`json_schema`) | obiekt z polami, wzorce (`pattern`), liczby, wyliczenia (`enum`) | serwer sam zamienia schemat na gramatykę |
| gramatyka GBNF (`grammar`) | zamknięta lista etykiet, stały format zdania, własny kształt | `root ::= "reklamacja" \| "faktura" \| ...` |

Wzór GBNF dla klasyfikacji: `assets/klasyfikacja.gbnf`. Schemat faktury: `assets/zadania-ocena.json`,
klucz `ekstrakcja.schemat`.

## Pułapka: /v1/chat/completions z response_format zwraca 400

Zmierzone na tym serwerze (llama-server 0.5.0-dev, Bielik 11B): `POST /v1/chat/completions` z `response_format`
(`json_schema` albo `json_object`) odpowiada `400 Failed to initialize samplers: std::exception`, nawet dla
najprostszego schematu. W dzienniku: `common_sampler_init: error initializing grammar sampler`. To samo
zapytanie z polem `grammar` w rozmowie działa, a `json_schema` w `/completion` i `/v1/completions` działa.

Obejście (tak robi `scripts/ocena-zadan.py`):

```bash
P=$(curl -s $A/apply-template -H 'Content-Type: application/json' -d "$(jq -n --arg t "$TEKST" \
  '{messages:[{role:"system",content:"Wyciągnij dane."},{role:"user",content:$t}]}')" | jq -r .prompt)
curl -s $A/completion -H 'Content-Type: application/json' \
  -d "$(jq -n --arg p "$P" --slurpfile s schemat.json '{prompt:$p,json_schema:$s[0],temperature:0,n_predict:200}')" \
  | jq -r .content
```

`/apply-template` nakłada szablon rozmowy modelu, więc prompt jest taki sam jak w rozmowie. Przed użyciem
`response_format` w aplikacji sprawdź je na swoim modelu jednym zapytaniem; jeśli dostajesz 400, użyj tej drogi.

## Zasady pisania schematu

1. **Każde pole `required`** i `additionalProperties: false`; inaczej model pomija trudne pola.
2. **Wzorce zamiast opisów**: `"pattern": "^[0-9]{10}$"` dla NIP wymusza dziesięć cyfr, `^[0-9]{4}-[0-9]{2}-[0-9]{2}$`
   datę RRRR-MM-DD. Wzorzec wymusza kształt, nie prawdę: NIP z dziesięciu cyfr może być błędny, więc sumę
   kontrolną NIP sprawdź w kodzie.
3. **Liczby jako `number`**, kwoty bez waluty; zaokrąglenia i zgodność netto + VAT = brutto sprawdzaj w kodzie.
4. **Wyliczenie zamiast wolnego tekstu** dla kategorii: `{"enum": ["reklamacja","faktura",...]}`.
5. **Instrukcja zostaje w promptcie**: gramatyka nie zastępuje opisu, co oznacza każde pole i w jakim formacie
   ma być data.
6. **`temperature` 0** dla ekstrakcji i klasyfikacji; wynik powtarzalny, więc da się go porównać z wzorcem.

## Limity długości

`n_predict` (w rozmowie `max_tokens`) ustaw na rozmiar odpowiedzi plus zapas: obcięty JSON przestaje być
poprawny mimo gramatyki. Dla faktury z pięcioma polami wystarcza 200.

## Co sprawdzić po odpowiedzi

- parsowanie (`jq -e .`), zgodność ze schematem (`jsonschema`), logika (suma, sprawdzenie NIP);
- odsetek odpowiedzi odrzuconych na próbie; próg wdrożenia ustal przed pomiarem (zwykle 95% pól trafionych, a
  reszta idzie do człowieka).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `references/wyjscie-ustrukturyzowane.md`
