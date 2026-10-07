---
skill: depcruise-baseline
danaco-id: danaco-id-0685
program: depcruise-baseline
plik: references/linia-bazowa-i-ignore-known.md
temat: "depcruise-baseline: czym jest linia bazowa znanych naruszeń, plik .dependency-cruiser-known-violations.json, współpraca z depcruise --ignore-known, pomiary kodów wyjścia na projekcie próbnym"
---

# Linia bazowa znanych naruszeń i --ignore-known

**Kiedy czytać ten plik.** Sięgnij po niego, gdy wprowadzasz reguły zależności w projekcie, który już je łamie, chcesz w CI zgłaszać tylko nowe naruszenia albo nie wiesz, dlaczego znane naruszenia nadal są raportowane. Fakty z rejestru (dependency-cruiser 18.3.1, zweryfikowano 2026-10-01) i pomiary z 02.10.2026.

## Po co linia bazowa

- Stary projekt ma zwykle dziesiątki naruszeń reguł i nie naprawisz ich naraz.
- Linia bazowa zapisuje obecne naruszenia jako znane.
- Kolejne uruchomienia z `--ignore-known` zgłaszają wyłącznie naruszenia nowe.
- W ten sposób bramka CI zatrzymuje pogorszenie, a projekt można naprawiać stopniowo.

## Plik linii bazowej

- Nazwa pliku: `.dependency-cruiser-known-violations.json`.
- Plik powstaje w bieżącym katalogu, więc uruchamiaj polecenie w korzeniu projektu.
- Plik jest listą obiektów; każdy opisuje jedno naruszenie: typ (`dependency`), moduł źródłowy (`from`), cel (`to`), typy zależności i regułę (nazwa oraz poziom).
- Dodaj plik do repozytorium, żeby CI miał te same znane naruszenia.

## Zapisanie linii bazowej

```
depcruise-baseline src --config .dependency-cruiser.js
```

Polecenie jest wycofywanym aliasem `dependency-cruiser --baseline`. W nowych skryptach rejestr zaleca polecenie `depcruise --baseline` z tym samym plikiem konfiguracji. Sprawdzonym wariantem na serwerze jest też:

```
depcruise src --config .dependency-cruiser.js --output-type baseline > .dependency-cruiser-known-violations.json
```

## Używanie linii bazowej

```
depcruise src --config .dependency-cruiser.js --ignore-known
```

- Bez `--ignore-known` znane naruszenia nadal są zgłaszane, mimo istnienia pliku.
- W pomiarze na projekcie próbnym (jedno naruszenie warstwy, jeden cykl, jedna sierota) wynik z `--ignore-known` miał kod 0, a komunikat wskazywał trzy ignorowane naruszenia.
- Po dodaniu nowego zakazanego importu `--ignore-known` zgłosiło jedno nowe naruszenie i zakończyło się kodem 1.

## Sprawdzenie pliku po zapisie

- Pomiar z 02.10.2026: alias `depcruise-baseline` zapisał pusty plik, który potem powodował błąd `should be valid json` przy `--ignore-known`.
- Rejestr z 01.10.2026: ten sam alias zapisał plik z wykrytym cyklem.
- Po każdym zapisie sprawdź, czy plik nie jest pusty (`test -s .dependency-cruiser-known-violations.json`) i czy zawiera nazwę oczekiwanej reguły.
- Gdy plik jest pusty, zapisz linię bazową wariantem z `--output-type baseline`.

## Zmniejszanie linii bazowej

1. Napraw część znanych naruszeń w kodzie.
2. Wygeneruj linię bazową ponownie.
3. Zatwierdź mniejszy plik w repozytorium.
4. Powtarzaj, aż plik zniknie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-baseline` · danaco-id-0685 · plik `references/linia-bazowa-i-ignore-known.md`
