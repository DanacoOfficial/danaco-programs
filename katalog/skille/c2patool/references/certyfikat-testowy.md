# c2patool — budowa testowego łańcucha certyfikatów i słownik digitalSourceType

Materiał uzupełniający do `SKILL.md`. **Certyfikat opisany tu jest wyłącznie do prób technicznych** — nigdy nie podpisuj nim materiału trafiającego do klienta lub publikacji (odbiorca zobaczy `signingCredential.untrusted`).

## Pełna procedura budowy testowego łańcucha (CA + certyfikat sygnujący)

```bash
# 1. Klucz i certyfikat własnego urzędu certyfikacji (CA)
openssl ecparam -name prime256v1 -genkey -noout -out ca-klucz.pem
openssl req -new -x509 -key ca-klucz.pem -out ca-cert.pem -days 60 \
  -subj "/CN=Danaco Nexus Test CA/O=Danaco/C=PL" \
  -addext "basicConstraints=critical,CA:true" \
  -addext "keyUsage=critical,keyCertSign,cRLSign"

# 2. Klucz i żądanie certyfikatu (CSR) dla certyfikatu sygnującego
openssl ecparam -name prime256v1 -genkey -noout -out klucz.pem
openssl req -new -key klucz.pem -out leaf.csr \
  -subj "/CN=Danaco Nexus Signer/O=Danaco/C=PL"

# 3. Podpisanie certyfikatu sygnującego przez własny CA
openssl x509 -req -in leaf.csr -CA ca-cert.pem -CAkey ca-klucz.pem \
  -CAcreateserial -out leaf-cert.pem -days 30 \
  -extfile <(printf "basicConstraints=critical,CA:false\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=critical,emailProtection\n")

# 4. Złączenie w jeden plik: certyfikat sygnujący + CA (w tej kolejności)
cat leaf-cert.pem ca-cert.pem > cert.pem
```

Plik `cert.pem` (leaf+CA) idzie do pola `sign_cert` manifestu, `klucz.pem` do pola `private_key`. `extendedKeyUsage=emailProtection` w tym przykładzie jest uproszczeniem do testów — c2pa-rs akceptuje kilka typowych `extendedKeyUsage` dla certyfikatów sygnujących; do certyfikatu produkcyjnego stosuj się do wymagań konkretnego wystawcy uczestniczącego w programie zaufania C2PA, nie do tego przykładu.

## Pełny przykładowy manifest JSON

```json
{
  "claim_generator": "danaco-nexus/1.0",
  "title": "Nazwa materiału",
  "format": "image/png",
  "assertions": [
    {
      "label": "c2pa.actions",
      "data": {
        "actions": [
          {
            "action": "c2pa.created",
            "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"
          }
        ]
      }
    }
  ],
  "alg": "es256",
  "sign_cert": "cert.pem",
  "private_key": "klucz.pem"
}
```

## Słownik `digitalSourceType` (kontrolowany przez IPTC, najczęstsze wartości)

| Wartość (pełny URI: `http://cv.iptc.org/newscodes/digitalsourcetype/...`) | Znaczenie |
|---|---|
| `trainedAlgorithmicMedia` | treść wygenerowana przez wytrenowany model AI (obraz/wideo/audio z modelu generatywnego) — **najczęściej właściwa wartość dla materiałów Nexusa z sd-cpp/ComfyUI/awatarów** |
| `compositeWithTrainedAlgorithmicMedia` | materiał złożony częściowo z treści AI, częściowo z innych źródeł (np. zdjęcie prawdziwe + wygenerowany element) |
| `algorithmicMedia` | treść algorytmiczna nie oparta o model uczenia maszynowego (np. proceduralnie generowana grafika) |
| `digitalCapture` | prawdziwe zdjęcie/nagranie z urządzenia cyfrowego, bez udziału AI |
| `digitalArt` | grafika cyfrowa stworzona ręcznie przez człowieka (bez AI) |
| `dataDrivenMedia` | wizualizacja/media wygenerowane z danych (wykresy, dashboardy) |
| `empty` | brak treści źródłowej (placeholder, do dalszego wypełnienia) |

Pełna, aktualna lista: rejestr IPTC (poza tym serwerem — do wglądu przy oficjalnej dokumentacji C2PA/IPTC). Do materiałów AI Nexusa najczęściej właściwe są `trainedAlgorithmicMedia` (pełna generacja) i `compositeWithTrainedAlgorithmicMedia` (częściowa, np. face swap na prawdziwym nagraniu).

## Typowe akcje w `c2pa.actions` poza `c2pa.created`

| Akcja | Kiedy użyć |
|---|---|
| `c2pa.created` | pierwsze powstanie pliku (manifest tworzący) |
| `c2pa.edited` | ogólna edycja treści |
| `c2pa.color_adjustments` | korekta koloru |
| `c2pa.cropped` | kadrowanie |
| `c2pa.resized` | zmiana rozmiaru |
| `c2pa.filtered` | zastosowanie filtra/efektu |
| `c2pa.published` | publikacja (ostatni krok łańcucha) |

Do kolejnej akcji w łańcuchu produkcji teoretycznie służy `--update -p poprzedni_plik.png -m manifest-kolejny-krok.json`. **Składnia sprawdzona w próbie na wersji 0.27.22 nie zadziałała**: zarówno `c2patool wynik.png -m manifest-update.json --update -o wynik-v2.png -f`, jak i wariant z jawnym `-p wynik.png`, kończą się błędem `Error: embedding manifest / Caused by: invalid claim content` przy manifeście JSON w tym samym kształcie co manifest tworzący (z polami `title`/`format`/`assertions`). Prawdopodobnie manifest „update” wymaga innej struktury (np. jawnego pola `ingredients` odwołującego się do rodzica zamiast polegania na `-p`/`--update`), której nie udało się ustalić w czasie dostępnym na testy. **Traktuj `--update` jako nieprzetestowaną, niepotwierdzoną funkcję w tej instalacji** — do budowy łańcucha wielu edycji na razie bezpieczniej jest za każdym razem tworzyć nowy pełny manifest `--create` na aktualnej wersji pliku, dokumentując poprzednie etapy opisowo w `title`/własnych polach, i zgłosić tę lukę do dalszego zbadania (dokumentacja `c2pa-rs` dla wersji 0.90.22 albo `c2patool --help update`/`c2patool help` dla ewentualnej podkomendy, której nie ma w tej wersji jako osobnego polecenia).
