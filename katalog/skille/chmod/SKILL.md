---
name: chmod
description: "Zmienia prawa dostępu plików i katalogów ósemkowo (640, 750) albo symbolicznie (u+x, g+rwX, o-rwx), także rekursywnie -R i według wzorca --reference (uutils coreutils 0.10). Używaj, gdy trzeba nadać skryptowi prawo wykonywania, zabezpieczyć plik z sekretami (600), dać grupie dostęp do całego projektu bez nadawania wykonywania plikom danych, ustawić setgid na katalogu współdzielonym albo zrozumieć, czemu po chmod inne konto straciło dostęp nadany przez ACL. Właściciela zmienia chown (root), kopię z prawami robi install -m."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0257
  program: chmod
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# chmod

`chmod` (uutils coreutils 0.10.0) zmienia bity praw. Konto zmienia prawa tylko własnych plików
(cudze: `Operation not permitted`).

## Kiedy użyć, a kiedy innego programu

- Prawa istniejących plików i katalogów: `chmod`.
- Kopia pliku od razu z prawami (wdrożenie skryptu, konfiguracja 600): `install -m`.
- Dostęp jednego konta bez zmiany grupy: ACL `setfacl -m u:agent:rX plik`; odczyt `getfacl -p`.
- Zmiana właściciela: `chown` — wymaga roota.

## Zapisy praw

| Zapis | Znaczenie |
|---|---|
| `600` / `640` / `750` | sekret tylko dla właściciela / odczyt grupy / katalog dla grupy |
| `u+x` | prawo wykonywania dla właściciela (skrypt) |
| `-R g+rwX,o-rwx` | grupa czyta i pisze; `X` = wykonywanie tylko katalogom i plikom już wykonywalnym |
| `g+s` (na katalogu) | setgid: nowe pliki dziedziczą grupę katalogu |
| `--reference=WZOR` | prawa jak w pliku wzorcowym |
| `-c` | wypisuje tylko faktyczne zmiany (`mode of 'f' changed from 0700 … to 0600 …`) |

## Pułapki

- **`chmod -R 755` nadaje wykonywanie wszystkim plikom** (dane, obrazy). Dla drzewa: `-R u=rwX,g=rX,o=`.
- **ACL i maska.** Na pliku z ACL (znak `+` w `ls -l`, np. katalogi `/danaco-nexus/danaco-programs/…`)
  bity grupy w `chmod` ustawiają maskę ACL: po `chmod 640` wpis `user:agent:rw-` staje się
  `#effective:r--`. Po chmod na takich plikach sprawdź `getfacl -p`.
- **Prawa pliku nie wystarczą**, gdy katalog nadrzędny nie daje `x` (przejścia) — `namei -l ŚCIEŻKA`.
- Błędny tryb (`chmod 999`) kończy się komunikatem `invalid digit found in string` bez nazwy pliku.

## Przepisy

### Sekret tylko dla właściciela i skrypt wykonywalny

```bash przepis
touch sekret.env skrypt.sh
chmod 600 sekret.env
chmod u+x skrypt.sh
stat -c '%a %n' sekret.env skrypt.sh
# oczekiwane: 600 sekret.env
```

### Drzewo projektu: X zamiast x

```bash przepis
mkdir -p proj/dane && touch proj/dane/tabela.csv && chmod 600 proj/dane/tabela.csv
chmod -R u=rwX,g=rX,o= proj
stat -c '%a %n' proj proj/dane proj/dane/tabela.csv
# oczekiwane: 750 proj/dane
# oczekiwane: 640 proj/dane/tabela.csv
```

### Prawa według wzorca

```bash przepis
touch wzor cel && chmod 640 wzor
chmod --reference=wzor cel
stat -c %a cel
# oczekiwane: 640
```

### chmod a maska ACL

```bash przepis
touch wspolny && setfacl -m u:root:rw wspolny
chmod 640 wspolny
getfacl -p wspolny | grep '^user:root'
# oczekiwane: #effective:r--
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chmod` · danaco-id-0257 · plik `SKILL.md`
