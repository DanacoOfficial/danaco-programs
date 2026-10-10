---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/napisy.md
temat: "Napisy wypalone i miękkie, polskie znaki, krój, styl ASS, rozmiary w pionie i poziomie, WebVTT"
---

# Napisy

## Kiedy czytać ten plik

Gdy film ma mieć napisy (dialog, tłumaczenie, treść dla osób oglądających bez dźwięku) albo tekst graficzny
(tytuł, dolny pasek). Wybór: wypalić w obraz, dodać jako ścieżkę, czy oddać osobny plik.

## Wypalone czy miękkie

| Odbiorca | Rozwiązanie | Powód |
|---|---|---|
| Reels, TikTok, Stories, wideo bez dźwięku | wypalone | platformy nie czytają ścieżek napisów |
| strona z `<video>` | miękkie: `<track kind="subtitles" src="napisy.vtt" srclang="pl">` | użytkownik włącza i wyłącza, dostępność |
| MKV do archiwum, odtwarzacz lokalny | miękkie ASS/SRT w MKV (`mkvmerge`) | zachowuje style |
| MP4 do klienta | miękkie `mov_text` albo osobny `.srt` | `mov_text` jest zawsze włączony domyślnie |
| film z tytułem, plansza, lower third | `drawtext` albo ASS | to grafika, nie dialog |

## Polskie znaki

Plik napisów ma być UTF-8 bez BOM-u; krój musi mieć glify ą ć ę ł ń ó ś ź ż. Krój wskazujesz zawsze jawnie:
`fontsdir=/danaco-nexus/danaco-programs/zasoby/kroje` i `FontName=` równe nazwie rodziny (`fc-list | grep -i figtree`).
Kroje zmienne (`Figtree[wght].ttf`) renderują grubość domyślną; `Bold=1` w stylu libass syntetyzuje pogrubienie
z kroju zmiennego. Statyczne pogrubienie (np. `IBMPlexMono-Bold.ttf`) jest bardziej przewidywalne w `drawtext`.
Brak glifów daje prostokąty — obejrzyj klatkę z polskim zdaniem („Zażółć gęślą jaźń”) zawsze przy nowym kroju.

## Rozmiary: ASS liczy w wysokości wirtualnej

libass przelicza `FontSize`, `MarginV`, `Outline` do wysokości wirtualnej 288 linii, jeżeli skrypt nie podaje
`PlayResY`. Przy SRT i `force_style` ustaw `PlayResX` i `PlayResY` na rzeczywiste wymiary filmu — wtedy wartości są w pikselach:

| Format | Wymiary | FontSize | MarginV (dół) | MarginL/R | Linia |
|---|---|---|---|---|---|
| poziomo 16:9 | 1920×1080 | 52–60 | 70–90 | 140 | do 42 znaków, 2 linie |
| pion 9:16 | 1080×1920 | 56–64 | 400–450 | 90 | do 28 znaków, 2–3 linie |
| kwadrat 1:1 | 1080×1080 | 48–54 | 120–140 | 80 | do 32 znaków, 2 linie |

Proporcje do zapamiętania: rozmiar ≈ 3% wysokości (2,8–3,3%); w pionie dolne 20–22% wysokości zasłania interfejs
aplikacji, więc `MarginV` ≥ 21% wysokości. Obrys `Outline=2–3` bez cienia (`Shadow=0`) daje czytelność na każdym tle.
Przepis 6 w `SKILL.md` pokazuje komplet dla 540×960.

```bash
subtitles=napisy.srt:fontsdir=/danaco-nexus/danaco-programs/zasoby/kroje:force_style='FontName=Figtree,Bold=1,FontSize=58,Outline=3,Shadow=0,MarginV=420,MarginL=90,MarginR=90,PlayResX=1080,PlayResY=1920'
```

## Czytelność treści (przed wypaleniem)

- Do 2 linii, do 42 znaków w linii (pion: 28); linię dziel na granicy frazy, nie w środku wyrażenia.
- Czas wyświetlenia: co najmniej 1 s, najwyżej 7 s; tempo do 17 znaków na sekundę (tempo szybsze nie jest czytane).
- Przerwa między napisami co najmniej 2 klatki.
- Treści wyjściowe z transkrypcji (`whisperx`) przejrzyj i skróć; surowy zapis mowy ma za dużo słów na sekundę.
- Kontrast: biały tekst z czarnym obrysem; półprzezroczysty pasek `BorderStyle=3` tylko na bardzo jasnych kadrach.

## Styl ASS dla tytułów i pasków

Dla lower thirds, tytułów animowanych i napisów z wieloma stylami pisz plik `.ass` (nagłówki `[Script Info]`
z `PlayResX/PlayResY`, `[V4+ Styles]`, `[Events]`) i wypal `ass=plik.ass:fontsdir=…`. Wejście i wyjście tekstu daje tag
`{\fad(300,300)}`, położenie `{\an2}` (dół środek), `{\pos(540,1500)}`. Tytuł o krótkim czasie życia robi się szybciej
`drawtext` z `enable='between(t,1,4)'` i `alpha='if(lt(t,0.4),t/0.4,1)'`.

## Napisy miękkie

```bash
# MP4: mov_text, domyślnie włączone (nie da się wyłączyć w MP4 flagą)
ffmpeg -i film.mp4 -i napisy.srt -map 0 -map 1 -c copy -c:s mov_text -metadata:s:s:0 language=pol film-napisy.mp4
# WebVTT do <track>
ffmpeg -i napisy.srt napisy.vtt
# MKV z flagą "forced" albo bez "default": mkvmerge --default-track-flag 0:0 -o wynik.mkv film.mkv napisy.srt
```

ASS w MP4 traci style, a napisów obrazkowych PGS MP4 nie przyjmuje (zostaje MKV albo wypalenie). Konwersja `.srt` ↔ `.vtt`
przez ffmpeg zachowuje tylko tekst i czas; przesunięcia i czyszczenie SRT: program `srt`.

## Tekst graficzny: drawtext

`drawtext=fontfile=…:textfile=tekst.txt:expansion=none:fontsize=h*0.06:fontcolor=white:x=(w-text_w)/2:y=h*0.8` —
rozmiar względem wysokości (tytuł `h*0.08–0.12`, napis `h*0.05–0.07`), margines bezpieczny co najmniej 5% krawędzi,
w pionie 9:16 górne 10% i dolne 20% wolne. Czytelność: `box=1:boxcolor=black@0.35:boxborderw=20` albo cień
`shadowcolor=black@0.6:shadowx=2:shadowy=2`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/napisy.md`
