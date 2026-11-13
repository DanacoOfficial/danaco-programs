---
skill: plantuml
danaco-id: danaco-id-0592
program: plantuml
plik: references/typy-diagramow.md
temat: "Składnia typów diagramów: sekwencja, ERD, C4, ikony chmurowe, aktywność, stany, klasy, Gantt, mapa myśli, przypadki użycia, wdrożenie, strony"
---

# Typy diagramów PlantUML — składnia i zastosowanie

## Kiedy czytać ten plik

Sięgnij tu, gdy wiesz już, jaki diagram ma powstać, i potrzebujesz poprawnej składni danego typu
(strzałki, krotności, bloki, makra C4, dni wolne w Gantcie). Wszystkie wzory renderowały się
z kodem 0 w PlantUML 1.2026.8 na serwerze.

## Sekwencja — kto z kim i w jakiej kolejności

```plantuml
@startuml
!theme plain
actor Klient
participant "Sklep WWW" as S
database "PostgreSQL" as DB
Klient -> S : Zamówienie
activate S
S -> DB : INSERT zamowienie
DB --> S : id=42
S --> Klient : Potwierdzenie (e-mail)
deactivate S
@enduml
```

Uczestnicy: `actor`, `participant`, `boundary`, `control`, `entity`, `database`, `collections`,
`queue`. Strzałki: `->` synchroniczna, `-->` odpowiedź, `->>` asynchroniczna, `-[#red]>` kolor.
Bloki: `alt/else/end`, `opt`, `loop`, `par`, `group`, `ref over`, `note left/right/over`.
Numeracja: `autonumber`; etapy: `== Płatność ==`.

## ERD — schemat bazy danych

```plantuml
@startuml
hide circle
skinparam linetype ortho
entity "klient" as k {
  *id : integer <<PK>>
  --
  nazwa : text
}
entity "zamowienie" as z {
  *id : integer <<PK>>
  --
  *klient_id : integer <<FK>>
}
k ||--o{ z : składa
@enduml
```

Krotności: `||` dokładnie jeden, `|o` zero lub jeden, `}|` jeden lub wiele, `}o` zero lub wiele.
Pola i separator `--` muszą być w osobnych wierszach — zapis encji w jednym wierszu daje kod 200.
`*` przed nazwą = kolumna wymagana. Schemat z istniejącej bazy SQLite: `scripts/erd-z-bazy.py`;
dla PostgreSQL te same dane dają `information_schema.columns` i `table_constraints` (`psql -At`).

## C4 — architektura (biblioteka w jarze, bez sieci)

```plantuml
@startuml
!include <C4/C4_Container>
Person(k, "Klient", "Kupuje online")
System_Boundary(s, "Sklep") {
  Container(w, "Aplikacja WWW", "Next.js", "Katalog i koszyk")
  ContainerDb(db, "Baza", "PostgreSQL 18", "Zamówienia")
}
Rel(k, w, "Używa", "HTTPS")
Rel(w, db, "Czyta i zapisuje", "SQL")
@enduml
```

Poziomy: `C4_Context`, `C4_Container`, `C4_Component`, `C4_Deployment`. Dodatki: `SHOW_LEGEND()`,
`LAYOUT_LEFT_RIGHT()`, `Rel_Down`, `Rel_R`. Nawiasy ostre w `!include <…>` oznaczają bibliotekę
standardową w jarze; inne biblioteki: `aws`, `awslib14`, `azure`, `gcp`, `k8s`, `kubernetes`,
`logos`, `material`, `office`, `tupadr3`, `archimate`, `eip`.

```plantuml
@startuml
!include <awslib14/AWSCommon>
!include <awslib14/Compute/Lambda>
Lambda(f, "Funkcja", "Python")
@enduml
```

## Aktywność — proces biznesowy

```plantuml
@startuml
start
:Zamówienie przyjęte;
if (Płatność OK?) then (tak)
  :Wysyłka;
else (nie)
  :Anuluj;
endif
stop
@enduml
```

Torby ról: `|Klient|`, `|Magazyn|` przed akcjami; równoległość `fork` / `fork again` / `end fork`;
pętle `while (warunek?)` … `endwhile`, `repeat` … `repeat while`.

## Stany — cykl życia obiektu

```plantuml
@startuml
[*] --> Nowe
Nowe --> Opłacone : płatność
Opłacone --> Wysłane
Wysłane --> [*]
@enduml
```

Stany złożone `state Realizacja { … }`, wybór `state wybor <<choice>>`. Eksport do automatu:
`--scxml`.

## Klasy

```plantuml
@startuml
class Zamówienie {
  +numer: int
  +suma(): decimal
}
Zamówienie "1" --> "*" Pozycja : zawiera
@enduml
```

Relacje: `<|--` dziedziczenie, `*--` kompozycja, `o--` agregacja, `..>` zależność, `..|>`
realizacja. `hide empty members`, `hide circle`, pakiety `package "Sklep" { … }`. Eksport XMI: `--xmi`.

## Gantt — harmonogram oferty

```plantuml
@startgantt
Project starts 2026-10-05
saturday are closed
sunday are closed
2026-11-11 is closed
[Projekt graficzny] requires 5 days
[Wdrożenie strony] requires 8 days
[Wdrożenie strony] starts at [Projekt graficzny]'s end
[Odbiór] happens at [Wdrożenie strony]'s end
@endgantt
```

Polskie święta wpisz ręcznie (`is closed`). `language pl` w tej wersji nie tłumaczy nazw miesięcy
(sprawdzone: nadal „October 2026”) — gdy klient potrzebuje polskich nazw, opisz miesiące w tytule.
Postęp: `[Projekt graficzny] is 40% completed`.

## Mapa myśli i WBS

```plantuml
@startmindmap
* Strona firmy
** Oferta
*** Usługi
** O nas
left side
** Kontakt
@endmindmap
```

`@startwbs` ma tę samą składnię gwiazdek — każdy liść to pakiet pracy do wyceny. Kolor gałęzi:
`*[#lightblue] Oferta`. Struktura JSON i YAML: `@startjson` / `@startyaml`, wyróżnienie
`#highlight "zamowienie" / "id"`.

## Przypadki użycia i wdrożenie

```plantuml
@startuml
left to right direction
actor Klient
rectangle Sklep {
  usecase "Złóż zamówienie" as UC1
  usecase "Wystaw fakturę" as UC2
}
Klient --> UC1
UC1 ..> UC2 : <<include>>
@enduml
```

```plantuml
@startuml
node "serwer aplikacji" {
  [Caddy] --> [Next.js]
}
node "serwer bazy" {
  database "PostgreSQL 18" as pg
}
[Next.js] --> pg : SQL/TLS
@enduml
```

## Tytuł, stopka, legenda, podział na strony

```plantuml
@startuml
title Płatność BLIK — wersja 1.2
footer Strona %page% z %lastpage%
legend right
  Kolor czerwony: błąd
endlegend
A -> B : krok 1
newpage Część 2
B -> C : krok 2
@enduml
```

`newpage` tworzy osobne pliki `nazwa.svg`, `nazwa_001.svg` — przetwarzaj wszystkie `nazwa*`.
Wielostronicowy PDF scal `qpdf --empty --pages nazwa*.pdf -- diagramy.pdf`.

## Czytelność

- Jeden diagram odpowiada na jedno pytanie, do 15–20 elementów; większy system dziel (poziomy C4).
- Sekwencje od inicjatora z lewej; procesy z góry na dół; długie nazwy — `left to right direction`.
- Strzałki opisuj czasownikiem i protokołem („zapisuje (SQL)”).
- Kolor tylko ze znaczeniem i z legendą; sprawdź czytelność w druku czarno-białym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `plantuml` · danaco-id-0592 · plik `references/typy-diagramow.md`
