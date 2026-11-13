---
skill: rsync
danaco-id: danaco-id-0337
program: rsync
plik: references/zdalne-i-wydajnosc.md
temat: "Transfer przez SSH, algorytm delta, ograniczenia piaskownicy, kompresja i limit pasma, wydajność dla wielu małych plików, alternatywy"
---

# Transfer zdalny i wydajność rsync

## Kiedy czytać ten plik

Czytaj go, gdy `rsync` ma przesyłać dane na inny serwer, gdy transfer jest wolny albo obciąża łącze, gdy trzeba oszacować czas
synchronizacji dużego drzewa lub wybrać narzędzie do chmury, archiwum albo kopii z retencją. Opcje opisuje
`references/opcje-i-filtry.md`, a lustro i migawki `references/lustro-migawki-wdrozenie.md`.

## Transfer przez SSH

```bash
rsync -a --stats src/ danaco-kvm-gra2:/tmp/proba/
```

Zasady:

1. Z sesji konta `danaco-official` działa alias hosta z `/etc/ssh/ssh_config.d/27-danaco-official.conf`; na celu musi być zainstalowany `rsync`, inaczej pojawia się
   `rsync: command not found` po stronie zdalnej.
2. W piaskownicy `run_program` agenta Nexusa port 22 jest zablokowany (proxy przepuszcza tylko 80 i 443), więc tam `rsync` działa
   tylko lokalnie. Zdalnie służy wtedy `rclone` po HTTPS albo tunel opisany w skillu `ssh`.
3. Wdrożenie zdalne zawsze zaczynaj od `--dry-run -i`.
4. Opcja `-e ssh` wskazuje transport, a zapis `user@host:/sciezka` albo alias określa cel.

## Algorytm delta

Pomiar z 01.10.2026 (plik losowy 50 MB i mały plik, transfer na `danaco-kvm-gra2`):

| Przebieg | Dane literalne | Dane dopasowane | Wysłane razem |
|---|---|---|---|
| pierwszy | 52 428 802 bajty | 0 | pełny plik, przyspieszenie 1,00 |
| po zmianie jednego bajtu w środku pliku | 7 240 bajtów | 52 421 560 bajtów | 36 352 bajty |

Algorytm delta (rolling checksum) przesłał około 0,07% pliku. Na dysku lokalnym, gdy źródło i cel są na tej samej maszynie,
`rsync` domyślnie wyłącza deltę (`--whole-file`), bo dysk i tak czyta całość. Delta działa więc tylko przez sieć, a lokalnie przewaga
nad `cp` to głównie zachowanie metadanych i inkrementalność.

## Kompresja i limit pasma

- `-z` ma sens na wolnym łączu i dla tekstu. Między serwerami Danaco oraz dla danych już skompresowanych (wideo, zip) tylko obciąża CPU.
  Lokalnie nie daje nic.
- `--bwlimit=10m` ogranicza transfer do 10 MB/s, żeby nie zająć całego łącza ani wejścia-wyjścia na współdzielonym serwerze.
- `--stats` podsumowuje liczbę plików, bajtów i przyspieszenie.

## Szacowanie czasu

Przed dużą synchronizacją uruchom `rsync -a --dry-run --stats src/ dst/` na reprezentatywnej próbce. Wynik pokazuje liczbę plików
i szacowany transfer bez ruszania danych, więc pozwala wychwycić niespodzianki (na przykład że wciągasz `node_modules`, bo
zapomniałeś o `--exclude`). To kosztuje ułamek pełnego przebiegu i chroni przed zajęciem dysku na godziny albo przed zapełnieniem dysku.

## Wiele małych plików

Wiele małych plików jest wolniejsze niż jeden duży (narzut na każdy plik). Dla ogromnej liczby drobnych plików rozważ `tar` do
jednego strumienia. Skanowanie drzewa samo w sobie kosztuje przy milionach plików, bo `rsync` zestawia stan źródła i celu. Gdy zależy
na czasie, a nie na idealnym lustrze, pomiń `--delete`.

## Wznawianie i postęp

`-P` (`--partial --progress`) pokazuje postęp per plik i zachowuje częściowo przesłane pliki, więc przerwanie nie marnuje przesłanego
fragmentu. Bez `--partial` przerwany transfer zostawia niekompletny plik, który `rsync` i tak dokończy przy kolejnym uruchomieniu.

## Miejsce na dysku

Dysk `/danaco-nexus` bywa zapełniony w około 82%, a dyski w innych środowiskach w 91–92%. Przed dużą synchronizacją sprawdź wolne miejsce
(`df -h`) i oszacuj transfer próbą na sucho. Cel i próby umieszczaj w `$TMPDIR` albo w katalogu projektu, nigdy w katalogu domowym
konta ani w `/danaco-nexus/danaco-programs`.

## Wybór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| synchronizacja drzew lokalnie lub przez SSH | `rsync` |
| chmura (S3, Drive, OneDrive) | `rclone` |
| pakowanie w jeden plik | `tar` |
| kopie z deduplikacją, szyfrowaniem i retencją | `restic`, `borg` |
| prosta jednorazowa kopia | `cp` |
| jednorazowa kopia strumieniem przez SSH | `tar -cf - \| ssh host 'tar -xf -'` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rsync` · danaco-id-0337 · plik `references/zdalne-i-wydajnosc.md`
