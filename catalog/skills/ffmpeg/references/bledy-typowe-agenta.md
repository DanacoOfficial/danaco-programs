---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy montażu i kodowaniu: błędy ze sposobem naprawy"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Przed pierwszym poleceniem w zadaniu o filmie i przy każdym wyniku, który „wygląda w porządku”, ale nie był oglądany ani mierzony.

## 1. CRF z przyzwyczajenia

Złe: `-crf 23`, bo „domyślny”. Plik jest za duży (czysta grafika) albo za zły (szum, ciemne sceny), a nikt tego nie wie.
Dobre: `scripts/dobierz-crf.sh film.mp4 x264 94 8` i CRF z pomiaru, zapisany w raporcie. Na obrazie spokojnym H.264 CRF 28
dał VMAF 95,5, a na szumiącym materiale już CRF 25 dał 87,5 i 4358 kb/s (`kodowanie-do-sieci.md`).

## 2. Założenie, że AV1 zawsze wygrywa

Złe: „AV1 jest nowszy, więc mniejszy”. Na materiale z ziarnem AV1 wyszedł większy o 10% niż H.264 przy tej samej jakości.
Dobre: pomiar na własnej próbce obu kodeków i wybór mniejszego; AV1 do strony ze znanym odbiorcą, H.264 jako zapas.

## 3. Brak oglądania wyniku

Złe: `ffprobe` pokazuje czas i kodek, więc „gotowe”. Napis wychodzi poza kadr, pierwsza klatka jest czarna, SAR jest zły.
Dobre: `scripts/arkusz-klatek.sh` i Read na PNG; osobno pierwsze i ostatnie 2 s; klatka z napisem po polsku przy nowym kroju.

## 4. Wielokrotne kodowanie stratne

Złe: wytnij (kodowanie), połącz (kodowanie), dodaj napisy (kodowanie), zmniejsz (kodowanie). Każdy krok dokłada artefakty.
Dobre: jeden graf `-filter_complex` do jednego kodowania końcowego; wyniki pośrednie w FFV1 albo `-crf 12` (`przeplyw-pracy.md`).

## 5. Cięcie `-c copy` bez sprawdzenia klatek kluczowych

Złe: `-ss 3 -t 2 -c copy` i wiara, że fragment ma 2 s i zaczyna się w 3. sekundzie. Wynik ma 2,16 s i zaczyna się na klatce
kluczowej. Dobre: kopiowanie tylko wtedy, gdy granica leży na klatce kluczowej (lista z `-skip_frame nokey`); inaczej rekompresja (`ciecie-i-laczenie.md`).

## 6. Napisy w rozmiarze „18”

Złe: `FontSize=18` z przepisu pod 1080p wypalone w pionie 1080×1920 — litery 4–5 razy za duże albo za małe, w zależności od `PlayRes`.
Dobre: `PlayResX/PlayResY` = wymiary filmu, `FontSize` ≈ 3% wysokości w pikselach, `MarginV` ≥ 21% wysokości w 9:16 (`napisy.md`, przepis 6).

## 7. Pion przez „crop na środek”

Złe: `crop=ih*9/16:ih` na każdym materiale — obiekt poza środkiem znika. Dobre: tło rozmyte (domyślnie), kadr z `SRODEK_X`
tylko dla stałego obiektu (`formaty-spolecznosciowe.md`).

## 8. `loudnorm` w jednym przebiegu

Złe: `-af loudnorm=I=-16` — dynamika ściśnięta, muzyka „oddycha”, wynik 192 kHz. Dobre: dwa przebiegi z `measured_*` i `aresample=48000`
(`scripts/loudnorm-dwuprzebiegowy.sh`), kontrola `ebur128` po wszystkim.

## 9. Przejścia z błędnym `offset` albo bez wyrównania strumieni

Złe: `xfade` na klipach o różnych kl./s i SAR → `-22`; albo `offset` liczony od początku klipu, przejście spada w środek filmu.
Dobre: `scripts/zlacz-z-przejsciami.sh` (wyrównanie i obliczenie przesunięć) albo wzór `offset_n = offset_{n-1} + długość_n − D`. Jedno przejście dla całego filmu.

## 10. Brak `yuv420p`, `faststart` i `setsar=1`

Złe: wynik z kamery 4:2:2 albo z RGB gra na komputerze autora, a nie w przeglądarce telefonu. Dobre: `-pix_fmt yuv420p -movflags +faststart`
i `setsar=1` w każdym poleceniu dla sieci; sprawdź `ffprobe`.

## 11. Polecenia w pętli bez `-nostdin`

Złe: `while read f; do ffmpeg -i "$f" …; done < lista` — przetwarza tylko pierwszy plik, bo ffmpeg zjada stdin. Dobre: `-nostdin` zawsze w skryptach.

## 12. Zmierzony wynik bez porównania z wzorcem

Złe: VMAF liczony między dwoma plikami o różnych wymiarach lub formatach (brak wyniku albo bezsensowny). Dobre: `format=yuv420p` po obu stronach,
ta sama rozdzielczość (`scale`), wzorzec w FFV1 z tych samych klatek (`dobierz-crf.sh` to robi).

## 13. Ciężkie kodowanie bez ograniczeń na współdzielonym serwerze

Złe: `libx265` bez `pools` i `nice` na 20-minutowym filmie, blokujące innych. Dobre: `nice -n 10`, `-threads 8`/`lp=8`/`pools=8`, `nohup … -progress`.

## 14. Własne wynalazki w nazwach i raportach

Plik końcowy nazywa się `film-wersja-pion.mp4`, nie `final_v2_new.mp4`. Raport zawiera polecenie, rozmiar, czas, VMAF i to, co obejrzano — nie przymiotniki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/bledy-typowe-agenta.md`
