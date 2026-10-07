# Przykład 3: orientacja w nieznanym repozytorium – mapa symboli

Kopia projektu `bramka` (narzędzie bramek jakości, 13 plików Pythona, 2797 wierszy, 126 199 B):
```bash
serena project create --language python --index --log-level WARNING . < /dev/null      # 2,63 s
python3 scripts/mapa-projektu.py . -o mapa.md
python3 scripts/serena-cli.py . --czas find_symbol '{"name_path_pattern": "main", "include_body": false}'
```
Mapa: 181 symboli w 2,5 s, 4656 znaków (np. `bramka/jezyk_go.py`: `wykryj`, klasa `Go` z metodami
`_pakiety`, `uruchom`, `_profil`, `_jakosc`, `_mutacje`, `_wydmuszki`). `find_symbol main` – 0,11 s
po starcie serwera (1,5 s): `bramka/glowny.py`, wiersze 68–136.

**Wartość:** agent wie, gdzie co jest, po przeczytaniu ~4% objętości kodu, i czyta potem tylko ciało
`main` (68 wierszy) zamiast całego `glowny.py`.
