---
name: jstatd
description: "jstatd z JDK 21 (Temurin 21.0.12.1) to demon RMI, który udostępnia dane monitorowania lokalnych JVM zdalnym klientom jps, jstat i VisualVM. Sięgaj po ten skill przy zleceniach: zdalne statystyki GC aplikacji Java, pokaż JVM innego serwera przez RMI, podłącz VisualVM do JVM bez agenta JMX, zbierz jstat -gcutil przez sieć, uruchom jstatd. Demon nie ma uwierzytelniania i nasłuchuje na wszystkich interfejsach, więc uruchamiaj go na wysokim porcie z zakresu zadania na czas próby i zatrzymaj po pracy. Lokalne statystyki bez demona daje jstat, jednorazową diagnozę jcmd, a rejestr nazw RMI to osobny program rmiregistry."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0761
  program: jstatd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jstatd — zdalny dostęp do statystyk JVM przez RMI

jstatd to niewielki demon, który publikuje dane monitorowania działających JVM (te same liczniki,
z których korzystają `jps` i `jstat`) przez Java RMI. Po jego uruchomieniu klienci `jps`, `jstat` i VisualVM
widzą JVM tej maszyny, także z innego hosta. Na jednym serwerze nie jest potrzebny, bo `jps` i `jstat`
czytają liczniki bezpośrednio.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jstatd` → `/danaco-nexus/danaco-programs/bin/jstatd`, JDK 21.0.12.1 Temurin |
| rejestr RMI | wbudowany, port z opcji `-p` (domyślnie 1099); komunikat startowy `jstatd started (bound to //:PORT/JStatRemoteHost)` |
| nasłuch | wszystkie interfejsy (`//:PORT`), bez uwierzytelniania |
| zakres widoczności | JVM konta, które uruchomiło demona |
| polityka bezpieczeństwa | niepotrzebna w JDK 21, bo menedżer bezpieczeństwa jest wyłączony; plik z `assets/` potrzebny tylko z `-J-Djava.security.manager=allow` |
| nazwa hosta | `danaco-nexus` rozwiązuje się na 127.0.1.1; lokalnie to działa, a zdalny klient wymaga `-J-Djava.rmi.server.hostname=ADRES` osiągalnego dla niego |

## Zasady pracy

1. **Uruchamiaj na czas próby.** Port jest otwarty na wszystkich interfejsach, a protokół nie ma
   uwierzytelniania — każdy z dostępem do portu odczyta statystyki procesów konta. Wybierz wolny port
   powyżej 20000 z zakresu zadania, zatrzymaj demona po numerze procesu, który uruchomiłeś.
2. **Zawsze `-J-Xmx64m`.** Demon jest JVM i bez limitu dostaje domyślnie 30 GB sterty maksymalnej.
3. **Adres w stubie to `hostname`.** Podaj `-J-Djava.rmi.server.hostname=127.0.0.1` dla klienta
   na tej samej maszynie, a dla zdalnego adres, pod którym klient dotrze do maszyny.
4. **Klient adresuje przez RMI:** `jps -l rmi://HOST:PORT`, `jstat -gcutil PID@HOST:PORT 1s 10`.
   Zawsze podaj liczbę próbek, bo `jstat` bez niej działa bez końca.
5. **`LC_ALL=C` przy parsowaniu** — polskie locale daje przecinek dziesiętny.
6. **Do monitoringu produkcji** wybierz JFR (`jcmd PID JFR.start`) albo eksporter JMX z uwierzytelnianiem.

## Procedura

1. Znajdź PID monitorowanej JVM: `jps -l`.
2. Uruchom jedno polecenie: `bash $SKILL_DIR/scripts/probka-rmi.sh PID 5`. Skrypt wybiera wolny port,
   startuje demona, listuje JVM przez RMI, pobiera próbki `jstat -gcutil` i zatrzymuje demona.
3. Do dłuższej obserwacji uruchom demona ręcznie (`jstatd -J-Xmx64m -J-Djava.rmi.server.hostname=127.0.0.1
   -p PORT &`), zapisz jego numer procesu, a po pracy zatrzymaj `kill`.
4. Dla klienta zdalnego dopasuj `hostname` i otwórz tylko niezbędny port (rejestr RMI `-p`); port obiektu
   ustawia `-r PORT`, żeby nie był losowy.

## Przepisy

### Przepis 1: opcje demona

```bash przepis
jstatd -h > pomoc.txt 2>&1 || true
cat pomoc.txt
# oczekiwane: usage: jstatd [-nr] [-p port] [-r rmiport] [-n rminame]
```

### Przepis 2: demon, lista JVM i statystyki przez RMI

```bash przepis
cat > Spij.java <<'EOF'
public class Spij { public static void main(String[] a) throws Exception { Thread.sleep(25000); } }
EOF
javac -d . Spij.java
java -Xmx32m -cp . Spij > /dev/null 2>&1 &
cel=$!
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
jstatd -J-Xmx64m -J-Djava.rmi.server.hostname=127.0.0.1 -p "$port" > demon.log 2>&1 &
demon=$!
sleep 3
grep -o 'bound to .*' demon.log | cut -c1-9
jps -l "rmi://127.0.0.1:$port" > lista.txt
LC_ALL=C jstat -gcutil "$cel@127.0.0.1:$port" 300 2 > gc.txt
kill "$demon" "$cel"
grep -c ' Spij$' lista.txt
head -n 1 gc.txt | tr -s ' ' | cut -c1-30
# oczekiwane: bound to
# oczekiwane: 1
# oczekiwane: S0 S1 E O M CCS YGC
```

### Przepis 3: demon z menedżerem bezpieczeństwa i plikiem polityki

```bash przepis
cat > Spij.java <<'EOF'
public class Spij { public static void main(String[] a) throws Exception { Thread.sleep(25000); } }
EOF
javac -d . Spij.java
java -Xmx32m -cp . Spij > /dev/null 2>&1 &
cel=$!
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
jstatd -J-Xmx64m -J-Djava.security.manager=allow -J-Djava.security.policy="$SKILL_DIR/assets/jstatd.policy" -p "$port" > demon.log 2>&1 &
demon=$!
sleep 3
jps -l "rmi://127.0.0.1:$port" > lista.txt
kill "$demon" "$cel"
grep -c ' Spij$' lista.txt
# oczekiwane: 1
```

### Przepis 4: skrypt paczki

```bash przepis
cat > Spij.java <<'EOF'
public class Spij { public static void main(String[] a) throws Exception { Thread.sleep(25000); } }
EOF
javac -d . Spij.java
java -Xmx32m -cp . Spij > /dev/null 2>&1 &
cel=$!
bash "$SKILL_DIR/scripts/probka-rmi.sh" "$cel" 2 > wynik.txt
kill "$cel"
grep -m1 -o 'bound to //:' wynik.txt
grep -c ' Spij$' wynik.txt
grep -m1 -o 'YGCT' wynik.txt
# oczekiwane: bound to //:
# oczekiwane: 1
# oczekiwane: YGCT
```

### Przepis 5: błędne użycie skryptu

```bash przepis
bash "$SKILL_DIR/scripts/probka-rmi.sh" abc > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: podaj PID procesu Java
```

### Przepis 6: monitoring innej maszyny

```bash przepis-bez-uruchomienia
# powód: wymaga drugiego hosta z uruchomionym jstatd i otwartym portem RMI
jps -l rmi://ADRES_HOSTA:PORT
jstat -gcutil PID@ADRES_HOSTA:PORT 1s 10
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| port otwarty dla całej sieci | jstatd wiąże `//:PORT` na wszystkich interfejsach | krótka próba, wysoki port, `kill` po pracy |
| klient zdalny nie łączy się | stub zawiera 127.0.1.1 | `-J-Djava.rmi.server.hostname=ADRES` osiągalny dla klienta |
| `RMI Registry not available at …:1099` | demon nie działa albo inny port | `-p PORT` i adres `rmi://127.0.0.1:PORT` |
| demon zajmuje dużo pamięci | brak limitu sterty | `-J-Xmx64m` |
| lista JVM zawiera obce procesy tego konta | demon widzi wszystkie JVM konta | ogranicz do potrzebnego PID |
| `jstat` nie kończy się | brak liczby próbek | `jstat … 1s 10` |
| przecinek w liczbach | polskie locale | `LC_ALL=C` |
| demon zostaje po pracy | uruchomiony w tle | `kill` numeru procesu, który uruchomiłeś (bez `pkill -f`) |

Szczegóły adresowania, portów RMI i VisualVM: `references/rmi-adresy-i-bezpieczenstwo.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/rmi-adresy-i-bezpieczenstwo.md](references/rmi-adresy-i-bezpieczenstwo.md) | gdy klient jest na innej maszynie, trzeba ustalić porty i adresy RMI albo ocenić ryzyko ekspozycji |
| [scripts/probka-rmi.sh](scripts/probka-rmi.sh) | gdy chcesz jednym poleceniem uruchomić demona, pobrać statystyki przez RMI i zatrzymać demona |
| [assets/jstatd.policy](assets/jstatd.policy) | gdy demon ma działać z włączonym menedżerem bezpieczeństwa |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jstatd` · danaco-id-0761 · plik `SKILL.md`
