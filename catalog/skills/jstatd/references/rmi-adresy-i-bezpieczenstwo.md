---
skill: jstatd
danaco-id: danaco-id-0761
program: jstatd
plik: references/rmi-adresy-i-bezpieczenstwo.md
temat: "jstatd: adresy i porty RMI, VisualVM, ekspozycja i alternatywy dla zdalnego monitoringu JVM"
---

# Adresy, porty i bezpieczeństwo jstatd

## Kiedy czytać ten plik

Czytaj go, gdy klient jstatd jest na innej maszynie, trzeba otworzyć konkretne porty, podłączyć VisualVM albo ocenić, czy demon może działać dłużej niż próba.

## Spis treści

1. Jak łączy się klient
2. Porty
3. Adres w stubie
4. VisualVM
5. Ekspozycja
6. Alternatywy

## 1. Jak łączy się klient

Klient odpytuje rejestr RMI demona (`rmi://HOST:PORT`), dostaje stub obiektu `JStatRemoteHost` i dalej rozmawia z
tym obiektem na porcie obiektu. Dlatego sama dostępność portu rejestru nie wystarcza — w zaporze musi być otwarty
także port obiektu.

## 2. Porty

- Port rejestru: opcja `-p PORT` (domyślnie 1099). Komunikat startowy podaje go jako `bound to //:PORT`.
- Port obiektu: bez `-r` wybierany losowo przy każdym starcie. Opcja `-r PORT` ustala go, co pozwala otworzyć
  dokładnie dwa porty.
- Nazwa obiektu w rejestrze: `-n NAZWA` (domyślnie `JStatRemoteHost`); `-nr` nie tworzy własnego rejestru, tylko
  używa już działającego (np. wspólnego z `rmiregistry`).

## 3. Adres w stubie

Stub przekazany klientowi zawiera adres hosta wyliczony z nazwy maszyny. Na danaco-nexus nazwa rozwiązuje się na
127.0.1.1 — lokalny klient łączy się mimo to (cały zakres 127/8 jest lokalny), zdalny nie. Wskaż adres jawnie:
`-J-Djava.rmi.server.hostname=ADRES`, gdzie ADRES jest osiągalny dla klienta. Błąd po stronie klienta wygląda jak
`ConnectException` do adresu, którego nie podałeś w URL.

## 4. VisualVM

VisualVM dodaje „Remote → Add Remote Host” z adresem maszyny; wymaga działającego jstatd i dostępu do obu portów.
Pokazuje listę JVM z wykresami pamięci i wątków. Do profilowania wymaga dodatkowo JMX, którego jstatd nie dostarcza.

## 5. Ekspozycja

- Brak uwierzytelniania i szyfrowania: każdy z dostępem do portów odczyta nazwy klas, argumenty i opcje procesów
  konta (mogą zawierać hasła podane w argumentach).
- Uruchamiaj demona na czas próby i zatrzymuj po numerze procesu, który uruchomiłeś.
- Przed udostępnieniem poza maszynę ogranicz źródła zaporą do jednego adresu klienta; dla danych wrażliwych zamiast
  tego użyj tunelu SSH (`ssh -L`) do portów demona.

## 6. Alternatywy

| Potrzeba | Narzędzie |
|---|---|
| statystyki lokalne | `jstat` bez demona |
| jednorazowa diagnoza po SSH | `ssh host 'jcmd PID …'` |
| ciągły monitoring z uwierzytelnianiem | JMX z hasłem i TLS albo eksporter metryk |
| analiza zdarzeń GC i pauz | nagranie JFR (`jcmd PID JFR.start`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jstatd` · danaco-id-0761 · plik `references/rmi-adresy-i-bezpieczenstwo.md`
