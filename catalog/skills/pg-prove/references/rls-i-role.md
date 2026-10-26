---
skill: pg-prove
danaco-id: danaco-id-1044
program: pg_prove
plik: references/rls-i-role.md
temat: "Testy polityk RLS i uprawnień ról w pgTAP: rola aplikacji, kontekst klienta, przypadek negatywny"
---

# Testy RLS i ról

## Kiedy czytać ten plik

Gdy test ma dowieść izolacji danych między klientami (Row Level Security), uprawnień roli
aplikacji albo tego, że zapis cudzego wiersza jest niemożliwy.

## Zasada

Właściciel tabeli omija polityki RLS, o ile tabela nie ma `FORCE ROW LEVEL SECURITY`. Test
uruchomiony jako właściciel (a tak działa każdy plik pg_prove) pokaże wszystkie wiersze i da
fałszywy obraz. Dlatego w transakcji testu przełącz się `SET LOCAL ROLE` na rolę, której używa
aplikacja, a kontekst klienta ustaw `set_config(…, true)` (lokalnie dla transakcji). Dodaj zawsze
przypadek negatywny: próba zmiany cudzego wiersza ma zmienić 0 wierszy.

## Przepis

```bash przepis
eval "$($SKILL_DIR/scripts/klaster-testowy.sh start k)"
trap "$SKILL_DIR/scripts/klaster-testowy.sh stop k" EXIT
psql -qX -v ON_ERROR_STOP=1 -f $SKILL_DIR/assets/rls-schemat.sql
pg_prove -v $SKILL_DIR/assets/rls.pg
sed 's/^SET LOCAL ROLE aplikacja;$//' $SKILL_DIR/assets/rls.pg > jako-wlasciciel.pg
pg_prove jako-wlasciciel.pg | grep -c 'Failed test' || true
# oczekiwane: ok 1 - acme widzi tylko swoje
# oczekiwane: ok 3 - cudzy wiersz bez zmian
# oczekiwane: Result: PASS
# oczekiwane: 3
```

`assets/rls-schemat.sql` zakłada tabelę z polityką po kolumnie `klient` i rolę `aplikacja`;
`assets/rls.pg` to wzorzec pliku testu: `SET LOCAL` ustawia rolę i kontekst klienta tylko w tej
transakcji, a `RESET ROLE` przed ostatnią asercją pozwala jako właściciel sprawdzić, że próba
zmiany cudzego wiersza nic nie zmieniła.

Ostatni przebieg pokazuje pułapkę: ten sam plik bez `SET LOCAL ROLE` pada na wszystkich trzech
testach, bo właściciel widzi i zmienia wiersze klienta `beta`. Funkcje pgTAP leżą w schemacie
`public`, więc rola testowa potrzebuje `USAGE` na schemacie i `EXECUTE` na funkcjach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-prove` · danaco-id-1044 · plik `references/rls-i-role.md`
