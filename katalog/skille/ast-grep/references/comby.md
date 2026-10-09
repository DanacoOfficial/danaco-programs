# comby – szablony z nawiasami (gdy ast-grep nie ma gramatyki albo zamiana jest „tekstowa z nawiasami”)

## Polecenie comby

`comby` (`/danaco-nexus/danaco-programs/bin/comby`) wyszukuje i zamienia kod strukturalnie, dla dowolnego języka: szablon z dziurami `:[nazwa]` rozumie nawiasy, cudzysłowy i komentarze, więc zmienia wywołania z zagnieżdżonymi argumentami tam, gdzie wyrażenie regularne zawodzi. Do wzorców opartych o drzewo składni konkretnego języka służy `ast-grep`; comby wygrywa przy językach bez gramatyki i przy szybkich, jednorazowych przepisaniach.

```
comby 'oblicz(:[a], :[b])' 'oblicz(:[b], :[a])' .py -d src -diff
```

| Opcja | Znaczenie |
|---|---|
| `-d KATALOG` | katalog do przeszukania (domyślnie bieżący) |
| `.py`, `.ts` (przyrostek po szablonach) | pliki o tym rozszerzeniu |
| `-diff` | podgląd zmian jako diff, bez zapisu |
| `-in-place` | zapis zmian do plików |
| `-stdin` `-stdout` | praca na standardowym wejściu i wyjściu (przy stdin potrzebny `-matcher .generic` lub przyrostek) |
| `-matcher .generic` | język ogólny, gdy nie ma wsparcia dla rozszerzenia |

Próba: `echo 'f(1, 2)' | comby 'f(:[a], :[b])' 'f(:[b], :[a])' -stdin -stdout -matcher .generic` zwraca `f(2, 1)`. Zawsze najpierw `-diff`, potem `-in-place`, a przed zapisem – czyste drzewo git.

