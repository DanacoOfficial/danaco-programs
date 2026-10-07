---
skill: open-screenshot-generator
danaco-id: danaco-id-0943
program: open-screenshot-generator
plik: references/praca-z-czlowiekiem.md
temat: "Przekazanie edytora grafikowi: dane w przeglądarce, materiały wejściowe, raport i programy pokrewne"
---

# Praca z człowiekiem przy edytorze zrzutów

## Kiedy czytać ten plik

Czytaj ten plik, gdy `open-screenshot-generator` ma posłużyć grafikowi, klientowi albo właścicielowi do pracy w
przeglądarce: przy przygotowaniu materiałów wejściowych, przy przekazaniu adresu edytora, przy
planowaniu ochrony pracy zapisanej w przeglądarce i przy wyborze programu pokrewnego do
poszczególnych kroków.

## Podział ról

W tym narzędziu pracę twórczą wykonuje człowiek, a agent zapewnia warunki. Rzetelny podział:

| Krok | Wykonawca | Uwagi |
|---|---|---|
| zdobycie zrzutów ekranu aplikacji | człowiek albo agent (z urządzenia lub emulatora) | źródło spoza edytora |
| uruchomienie serwera edytora | agent | `$SKILL_DIR/scripts/uruchom-serwer.sh` |
| przekazanie adresu i dostępu | agent | adres, port, tunel SSH |
| dodanie zrzutów, ramek, napisów, tłumaczeń | człowiek | w interfejsie przeglądarki |
| eksport PNG i MP4 | człowiek | z poziomu interfejsu |
| zatrzymanie serwera | agent | po zakończeniu pracy człowieka |
| kontrola jakości eksportu | człowiek | agent może sprawdzić tylko pliki, które człowiek mu poda |

Dzięki takiemu podziałowi raport nie obiecuje niczego, czego agent nie wykonał. Zdanie „zrzuty są
gotowe” wolno napisać dopiero po tym, jak człowiek je wyeksportował i potwierdził.

## Dane projektu żyją w przeglądarce

Projekt i tłumaczenia edytor zapisuje w `localStorage` przeglądarki człowieka. To mechanizm
przechowywania danych w przeglądarce, przypisany do adresu strony (schemat, nazwa hosta i port).
Z tego wynikają konkretne zasady pracy.

### Co może zniknąć

- Wyczyszczenie danych przeglądarki (historia, ciasteczka i dane witryn) usuwa projekt.
- Zmiana portu serwera zmienia adres, więc przeglądarka pokaże pusty edytor.
- Zmiana nazwy hosta (`localhost` zamiast `127.0.0.1`) ma ten sam skutek.
- Użycie innej przeglądarki albo innego profilu przeglądarki daje osobne dane.
- Użycie innego komputera daje osobne dane, bo nic nie jest zapisane na serwerze.
- Praca w oknie prywatnym zwykle znika po jego zamknięciu.

### Co z tego robi agent

1. Ustal z człowiekiem jeden stały adres (port i nazwę hosta) i nie zmieniaj go między sesjami.
2. Przekaż mu ten adres w pełnej postaci do wklejenia w pasek adresu.
3. Uprzedź go, że projekt jest w jego przeglądarce, i poproś o eksport gotowych plików zaraz po
   skończeniu, zamiast liczyć na to, że projekt poczeka.
4. Nie kasuj i nie podmieniaj niczego po stronie serwera w trakcie jego pracy: nie ma tam jego
   danych, ale restart na innym porcie wygląda dla niego jak utrata projektu.
5. Gdy człowiek zgłasza, że „praca zniknęła”, najpierw sprawdź, czy otwiera ten sam adres w tej
   samej przeglądarce i profilu, zanim zaczniesz szukać usterki.

Programu nie przerabiaj, żeby zapisywał projekty na serwerze: wpis rejestru ma status „działa”, a
zmiany w programie nie należą do zakresu pracy nad skillem.

## Materiały wejściowe

Edytor składa kompozycje ze zrzutów ekranu aplikacji. Skąd je wziąć zależy od zlecenia.

### Zrzuty dostarczone przez człowieka

Najprostszy przypadek: człowiek ma gotowe zrzuty z telefonu lub makiety i sam wczytuje je w
interfejsie. Agent nie musi niczego przygotowywać poza edytorem. Pamiętaj tylko o dostępie do
plików: człowiek pracuje w przeglądarce na własnym komputerze i wczytuje pliki ze swojego dysku,
nie z serwera.

### Zrzuty z urządzenia Android

Gdy aplikacja działa na urządzeniu lub w emulatorze podłączonym przez `adb`, zrzut ekranu zapisuje
się poleceniem `adb exec-out screencap -p`. Przykład użycia z przekierowaniem do pliku:

```bash przepis-bez-uruchomienia
# powód: wymaga podłączonego urządzenia lub uruchomionego emulatora Android
adb exec-out screencap -p > ekran-1.png
```

Zanim użyjesz `adb`, przeczytaj jego opis w katalogu programów: tam są wymagania, uruchamianie
emulatora i pułapki. Emulator Android 15 dostępny jest także jako maszyna wirtualna (strefa
`android`), do której wchodzi się przez `danaco-srodowisko`; skill maszyny opisuje jej zasady. Wyniki
z maszyny trzeba pobrać przed jej zatrzymaniem, bo sesja strefy znika po `stop`.

### Zrzuty ze strony WWW lub aplikacji webowej

Gdy aplikacja jest stroną WWW (na przykład PWA), zrzut jej widoku zrobi `shot-scraper` albo
`playwright`. Oba programy mają własne skille; tam szukaj opcji rozmiaru okna i czekania na
załadowanie treści. Rozmiar okna ustaw tak, jak ma wyglądać ekran w sklepie.

### Co sprawdzić przed przekazaniem zrzutów

- czy zrzuty pokazują ekrany, które klient naprawdę chce pokazać, a nie ekrany pośrednie lub
  błędów;
- czy nie ma na nich danych osobowych ani prywatnych treści, które nie powinny trafić do sklepu;
- czy mają jednolity rozmiar w obrębie serii;
- czy wymiary pasują do wymagań sklepu. Wymagania co do rozmiarów i liczby zrzutów zmieniają się w
  czasie, więc sprawdź je w aktualnych wytycznych sklepu, a nie z pamięci i nie z tego pliku.

## Co przekazać człowiekowi

Dobra wiadomość do człowieka jest krótka i kompletna. Zawiera:

1. adres edytora do wpisania w przeglądarce;
2. sposób dojścia do niego (tunel SSH z gotową komendą, jeśli siedzi przy innym komputerze);
3. informację, że projekt zapisuje się w jego przeglądarce, pod tym adresem;
4. prośbę o wyeksportowanie plików po skończeniu i zapisanie ich w ustalonym miejscu;
5. informację, kiedy serwer zostanie zatrzymany albo że zostaje włączony do odwołania.

Nie wklejaj człowiekowi instrukcji obsługi interfejsu edytora z pamięci. Paczka nie opisuje
poszczególnych przycisków i pól, bo nie ma ich w źródłach; człowiek zobaczy je na ekranie.

## Raport z pracy agenta

Raport po zadaniu z `open-screenshot-generator` ma cztery elementy:

| Element | Przykładowa treść |
|---|---|
| stan serwera | działa na porcie 9002 od godziny X, kod 200, tytuł zgodny |
| dostęp | adres i komenda tunelu przekazane człowiekowi |
| dowód renderowania | plik podglądu i jego wymiary, jeśli został wykonany |
| co zostaje po stronie człowieka | wczytanie zrzutów, napisy, tłumaczenia, eksport PNG i MP4 |

Jeśli serwer został zatrzymany, dopisz potwierdzenie zwolnienia portu. Jeśli został zostawiony,
dopisz numer procesu i sposób zatrzymania (`$SKILL_DIR/scripts/zatrzymaj-serwer.sh <pid> <port>`
albo sygnał TERM dla procesu).

## Programy pokrewne

Wpis rejestru wymienia cztery programy powiązane z `open-screenshot-generator`. Rola każdego w tym
kontekście:

| Program | Rola przy zrzutach do sklepów |
|---|---|
| `caddy` | serwer plików statycznych; zadanie, które edytor realizuje przez nakładkę, więc zwykle nie trzeba go uruchamiać osobno |
| `shot-scraper` | zrzuty stron WWW jako materiał wejściowy |
| `hyperframes` | automatyczne kadry i materiały wideo bez człowieka; zamiennik, gdy człowiek nie ma uczestniczyć |
| `adb` | zrzuty z urządzeń i emulatorów Android jako materiał wejściowy |

Przy każdym z nich sprawdź w opisie programu, jak go wywołać, zanim użyjesz go po raz pierwszy w
sesji. Dotyczy to także podstawowych poleceń, bo obsługa serwera programów blokuje uruchomienie
programu, którego opisu nie przeczytano.

## Typowe sytuacje i właściwa reakcja

| Sytuacja | Reakcja |
|---|---|
| „zrób zrzuty do App Store z napisami po angielsku i niemiecku” | uruchom edytor i przekaż go człowiekowi; napisy i tłumaczenia wpisuje człowiek; jeśli ma być w pełni automatycznie, zaproponuj `playwright` ze stroną HTML i uzgodnij zakres |
| „sprawdź, czy generator zrzutów działa” | kod 200, tytuł, ewentualnie podgląd; zatrzymaj serwer; raport z potwierdzeniem zwolnienia portu |
| „nie widzę mojego projektu” | sprawdź adres, host, port, przeglądarkę i profil; nie szukaj usterki w serwerze |
| „potrzebuję dostępu z domu” | podaj komendę tunelu SSH i dokładny adres w przeglądarce |
| „wyeksportuj mi gotowe zrzuty” | powiedz wprost, że eksport robi człowiek w interfejsie albo wymaga osobnego rozpoznania i sterowania przeglądarką |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `open-screenshot-generator` · danaco-id-0943 · plik `references/praca-z-czlowiekiem.md`
