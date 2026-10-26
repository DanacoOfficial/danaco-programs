---
skill: rmiregistry
danaco-id: danaco-id-0850
program: rmiregistry
plik: references/rmi-porty-i-classpath.md
temat: "Java RMI: rola rejestru, porty rejestru i obiektów, adres w stubie, ładowanie klas i diagnoza połączeń"
---

# Porty, adresy i classpath w RMI

## Kiedy czytać ten plik

Czytaj go, gdy klient RMI nie łączy się z serwerem, rejestracja obiektu kończy się wyjątkiem albo trzeba przygotować regułę zapory dla aplikacji RMI.

## Spis treści

1. Role: rejestr, serwer, klient
2. Porty
3. Adres w stubie
4. Ładowanie klas
5. Diagnoza
6. Alternatywy

## 1. Role: rejestr, serwer, klient

- Rejestr (`rmiregistry`) przechowuje pary nazwa → stub. Nie wykonuje metod aplikacji.
- Serwer eksportuje obiekt (`UnicastRemoteObject.exportObject`), co otwiera port obiektu, i zapisuje jego stub
  w rejestrze (`rebind`).
- Klient pobiera stub z rejestru (`lookup`) i woła metody — te połączenia idą już bezpośrednio do portu obiektu.

## 2. Porty

| Port | Kto ustala | Uwagi |
|---|---|---|
| rejestru | argument `rmiregistry PORT` (domyślnie 1099) | klient podaje go w `LocateRegistry.getRegistry(host, port)` |
| obiektu | drugi argument `exportObject(obiekt, PORT)`; 0 = losowy | do zapory użyj stałego numeru |

Reguła zapory dla aplikacji RMI musi przepuszczać oba porty. Rejestr akceptuje `bind` i `rebind` tylko z lokalnej
maszyny, ale `lookup` z dowolnej.

## 3. Adres w stubie

Stub zawiera adres serwera aplikacji wyliczony z nazwy maszyny; na danaco-nexus nazwa rozwiązuje się na 127.0.1.1.
Serwer aplikacji ustawia więc `-Djava.rmi.server.hostname=ADRES`, gdzie ADRES jest osiągalny dla klienta
(lokalnie `127.0.0.1`). Objaw błędu: `lookup` się udaje, a pierwsze wywołanie metody kończy się
`ConnectException` do adresu, którego klient nie podał.

## 4. Ładowanie klas

Rejestr deserializuje stub, więc potrzebuje klas interfejsu zdalnego. Trzy sposoby:

1. `rmiregistry -J-cp -J/ścieżka/do/klas PORT` — najprostszy, interfejs na classpath rejestru.
2. Zmienna `CLASSPATH` ustawiona przed startem.
3. Zdalne ładowanie przez `java.rmi.server.codebase` — wymaga menedżera bezpieczeństwa, w JDK 21 wycofywanego;
   nie stosuj w nowym kodzie.

Bez klas rejestracja kończy się `UnmarshalException ... ClassNotFoundException: Usluga` po stronie serwera aplikacji.

## 5. Diagnoza

| Objaw | Sprawdź |
|---|---|
| `Connection refused` do rejestru | czy rejestr działa i na jakim porcie; czy minęły 2 s od startu |
| `NotBoundException` | nazwa w `lookup` zgodna z nazwą w `rebind`; czy serwer zdążył się zarejestrować |
| `ConnectException` przy wywołaniu | `hostname` w serwerze, port obiektu w zaporze |
| `UnmarshalException` | klasy interfejsu na classpath rejestru i klienta, zgodna wersja |
| serwer nie kończy się | wątki RMI nie są demonami — `System.exit` albo `timeout` |
| ostrzeżenia `setSecurityManager` | normalne w JDK 21 |

## 6. Alternatywy

Nowy kod rozproszony buduj na HTTP (API REST) lub gRPC (`protoc`, `grpcurl`) — mają uwierzytelnianie, szyfrowanie
i narzędzia diagnostyczne, których RMI nie zapewnia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rmiregistry` · danaco-id-0850 · plik `references/rmi-porty-i-classpath.md`
