---
name: rmiregistry
description: "rmiregistry z JDK 21 (Temurin 21.0.12.1) uruchamia rejestr nazw Java RMI: serwery zapisują w nim nazwane zdalne obiekty, a klienci je wyszukują i wywołują. Sięgaj po ten skill przy zleceniach: uruchom rejestr RMI, przetestuj aplikację Java opartą na RMI, rejestracja zdalnego obiektu kończy się ClassNotFoundException, klient RMI nie łączy się z serwerem, ustal porty i adres w stubie. Rejestr działa do przerwania, więc uruchamiaj go na własnym wysokim porcie z limitem sterty i zatrzymaj po pracy, a klasy interfejsu zdalnego muszą być na jego classpath. Nowe aplikacje rozproszone to HTTP lub gRPC, a statystyki JVM przez RMI daje jstatd."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0850
  program: rmiregistry
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# rmiregistry — rejestr nazw Java RMI

rmiregistry uruchamia rejestr, w którym serwery RMI zapisują nazwane zdalne obiekty, a klienci je odnajdują
(`lookup`) i wołają. Potrzebujesz go tylko wtedy, gdy testujesz albo uruchamiasz aplikację Java opartą na RMI.
Nowe aplikacje rozproszone buduje się dziś na HTTP lub gRPC, więc to narzędzie zwykle służy do obsługi starszego kodu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rmiregistry` → `/danaco-nexus/danaco-programs/bin/rmiregistry`, JDK 21.0.12.1 Temurin |
| składnia | `rmiregistry [-J<opcja JVM>] [PORT]`, domyślny port 1099 |
| działanie | proces działa do przerwania, nie ma opcji zatrzymania |
| uruchomienie | wypisuje ostrzeżenia `System::setSecurityManager` (wycofywany menedżer bezpieczeństwa) — to szum, nie błąd |
| przyjmowanie rejestracji | rejestr przyjmuje `bind` i `rebind` tylko z maszyny, na której działa |

## Zasady pracy

1. **Własny port, nie 1099.** Wybierz wolny port powyżej 20000 z zakresu zadania (przepis 3) i zatrzymaj rejestr
   po numerze procesu, który uruchomiłeś (`kill "$pid"`). Nie używaj `pkill -f`.
2. **Zawsze `-J-Xmx64m`.** Rejestr jest JVM i bez limitu dostaje domyślnie 30 GB sterty maksymalnej.
3. **Klasy interfejsu zdalnego na classpath rejestru:** `rmiregistry -J-cp -Jklasy PORT`. Bez nich rejestracja
   obiektu kończy się `ClassNotFoundException` po stronie serwera aplikacji (przepis 4).
4. **Adres w stubie:** serwer aplikacji ustawia `-Djava.rmi.server.hostname=ADRES` osiągalny dla klienta;
   lokalnie `127.0.0.1`. Bez tego stub może wskazywać 127.0.1.1, a zdalny klient się nie połączy.
5. **Port obiektu to osobny port.** Eksport `UnicastRemoteObject.exportObject(obiekt, 0)` wybiera losowy;
   do zapory użyj stałego numeru w drugim argumencie.
6. **Wątki serwera RMI nie są demonami.** Serwer kończ jawnie (`System.exit`) albo przez `timeout`, inaczej
   proces zostaje po błędzie.

## Procedura

1. Zdecyduj, czy RMI jest konieczne (istniejąca aplikacja); w innym wypadku wybierz HTTP lub gRPC.
2. Skompiluj interfejs zdalny i serwer; zapisz klasy w jednym katalogu.
3. Uruchom rejestr z tymi klasami na classpath i wolnym portem; poczekaj kilka sekund na start.
4. Uruchom serwer aplikacji z `-Djava.rmi.server.hostname`, potem klienta; sprawdź odpowiedź.
5. Zatrzymaj klienta, serwer i rejestr po numerach procesów, które uruchomiłeś; usuń katalog roboczy.
6. Dla gotowego przykładu użyj `bash $SKILL_DIR/scripts/demo-rmi.sh $SKILL_DIR/assets Zosia`.

## Przepisy

Przykład w `assets/`: interfejs `Usluga`, serwer `Serwer` (rejestruje obiekt i czeka zadaną liczbę sekund)
oraz `Klient` (wyszukuje i wywołuje).

### Przepis 1: składnia rejestru

```bash przepis
rmiregistry -h > pomoc.txt 2>&1 || true
grep -m1 -o 'Usage: rmiregistry <options> <port>' pomoc.txt
# oczekiwane: Usage: rmiregistry <options> <port>
```

### Przepis 2: kompilacja przykładu

```bash przepis
javac -Xlint:all -d klasy "$SKILL_DIR/assets/Usluga.java" "$SKILL_DIR/assets/Serwer.java" "$SKILL_DIR/assets/Klient.java"
ls klasy | sort | tr '\n' ' '
# oczekiwane: Klient.class Serwer.class Usluga.class
```

### Przepis 3: rejestr, serwer i klient

```bash przepis
javac -d klasy "$SKILL_DIR/assets/Usluga.java" "$SKILL_DIR/assets/Serwer.java" "$SKILL_DIR/assets/Klient.java"
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
rmiregistry -J-Xmx64m -J-cp -J"$PWD/klasy" "$port" > rejestr.log 2>&1 &
rejestr=$!
sleep 2
java -Xmx64m -Djava.rmi.server.hostname=127.0.0.1 -cp klasy Serwer "$port" 15 > serwer.log 2>&1 &
serwer=$!
sleep 3
timeout 30 java -Xmx64m -cp klasy Klient "$port" Zosia
head -n 1 serwer.log
kill "$serwer" "$rejestr"
# oczekiwane: Witaj, Zosia!
# oczekiwane: zarejestrowano: Usluga
```

### Przepis 4: rejestr bez klas interfejsu

```bash przepis
javac -d klasy "$SKILL_DIR/assets/Usluga.java" "$SKILL_DIR/assets/Serwer.java" "$SKILL_DIR/assets/Klient.java"
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
rmiregistry -J-Xmx64m "$port" > rejestr.log 2>&1 &
rejestr=$!
sleep 2
timeout 20 java -Xmx64m -cp klasy Serwer "$port" 5 > serwer.log 2>&1 || true
kill "$rejestr"
grep -m1 -o 'ClassNotFoundException: Usluga' serwer.log
# oczekiwane: ClassNotFoundException: Usluga
```

### Przepis 5: skrypt paczki

```bash przepis
bash "$SKILL_DIR/scripts/demo-rmi.sh" "$SKILL_DIR/assets" Ala > wynik.txt
cat wynik.txt
# oczekiwane: zarejestrowano: Usluga
# oczekiwane: Witaj, Ala!
```

### Przepis 6: błędne użycie skryptu

```bash przepis
bash "$SKILL_DIR/scripts/demo-rmi.sh" /nie/ma/takiego/katalogu > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: podaj katalog z Usluga.java
```

### Przepis 7: rejestr na domyślnym porcie

```bash przepis-bez-uruchomienia
# powód: port 1099 może być zajęty przez inną usługę, a rejestr działa do przerwania
rmiregistry &
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ClassNotFoundException` przy rejestracji | brak klas interfejsu na classpath rejestru | `rmiregistry -J-cp -Jklasy PORT` |
| ostrzeżenia `setSecurityManager` przy starcie | wycofywany mechanizm w JDK 21 | zignoruj, to nie błąd |
| `Connection refused` z klienta | rejestr jeszcze nie wystartował albo zły port | poczekaj 2 s, sprawdź numer portu |
| klient zdalny nie łączy się z obiektem | stub z adresem 127.0.1.1 | `-Djava.rmi.server.hostname=ADRES` w serwerze aplikacji |
| `bind` odrzucony | próba rejestracji z innej maszyny | rejestruj z maszyny rejestru |
| serwer nie kończy się po błędzie | wątki RMI nie są demonami | `System.exit` albo `timeout` |
| port 1099 zajęty | inna usługa | własny port z zakresu zadania |
| rejestr zostaje po pracy | działa do przerwania | `kill` numeru procesu, który uruchomiłeś |

Szczegóły działania RMI i zapory: `references/rmi-porty-i-classpath.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/rmi-porty-i-classpath.md](references/rmi-porty-i-classpath.md) | gdy diagnozujesz połączenie RMI, porty obiektów, adres w stubie albo ładowanie klas |
| [scripts/demo-rmi.sh](scripts/demo-rmi.sh) | gdy chcesz jednym poleceniem zobaczyć działający rejestr, serwer i klienta |
| [assets/Usluga.java](assets/Usluga.java) | gdy potrzebujesz wzoru interfejsu zdalnego |
| [assets/Serwer.java](assets/Serwer.java) | gdy potrzebujesz wzoru serwera rejestrującego obiekt w rejestrze |
| [assets/Klient.java](assets/Klient.java) | gdy potrzebujesz wzoru klienta wyszukującego obiekt po nazwie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rmiregistry` · danaco-id-0850 · plik `SKILL.md`
