---
skill: ocrmypdf
danaco-id: danaco-id-0423
program: ocrmypdf
plik: references/integracje.md
temat: "Współpraca z libreoffice, pdfcpu, unpaper, verapdf, paddleocr i ocr-vlm"
---

# Współpraca z innymi programami

Kiedy czytać ten plik: gdy zadanie zaczyna się przed OCR (skan, dokument Office) albo kończy po nim (łączenie, PDF/A).

Granica paczki: `ocrmypdf` rozpoznaje tekst skanu. Edycja gotowego PDF i pakiet biurowy mają własne paczki wiodące;
nie powtarzaj ich wiedzy, odsyłaj.

| Etap potoku | Program | Po co | Gdzie wiedza |
|---|---|---|---|
| dokument Office jako źródło | `libreoffice` | DOCX, XLSX, PPTX, ODT do PDF z tekstem natywnym; wtedy OCR jest zbędny, a tekst wyjdzie bezbłędnie | paczka `libreoffice` |
| skan z drukarki bez czyszczenia | `unpaper` | prostowanie, usuwanie czarnych krawędzi i szumu przed OCR; pomaga przy skanach krzywych powyżej 2–3°, przy lekkim przekrzywieniu nie | paczka `unpaper` |
| obrót stron, usuwanie pustych, łączenie partii | `pdfcpu` | `rotate` strony oznaczonej „confidence too low", `pages remove`, `merge`, `split` przed OCR i po nim | paczka `pdfcpu` |
| silnik na słabe strony | `paddleocr` | wtyczka `scripts/silnik-paddleocr.py` | pomiar: `references/pomiar-silnikow.md` |
| wycinek odręczny lub krytyczny | `ocr-vlm` | jedna data, podpis, kwota; zawsze z drugim silnikiem | paczka `ocr-vlm` |
| zgodność archiwalna | `verapdf` | `verapdf --flavour 2b wynik.pdf` po ostatnim kroku; wynik `ocrmypdf` jest PDF/A-2b, ale scalanie i edycja w `pdfcpu` mogą to zepsuć | paczka `verapdf` |

## Kolejność w łańcuchu

1. Rozpoznaj, czy plik w ogóle potrzebuje OCR: `pdftotext plik.pdf - | wc -w` (kilkaset słów na stronę oznacza tekst natywny).
2. Jeśli skan jest krzywy powyżej 2–3° albo ma czarne brzegi: `unpaper` na stronach, dopiero potem OCR.
3. Szybki przebieg i ponowny OCR słabych stron: `scripts/potok-ocr.sh`.
4. Złożenie partii (zakładki, numeracja, znak wodny) w `pdfcpu`; po edycji ponownie `verapdf`, jeśli ma być PDF/A.
5. Gdy po ostatnim kroku trzeba wrócić do PDF/A: `ocrmypdf --skip-text wy.pdf wy-pdfa.pdf` (strony z tekstem pomija, zapisuje PDF/A-2b).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocrmypdf` · danaco-id-0423 · plik `references/integracje.md`
