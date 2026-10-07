# dekompilacja-android — pozostałe flagi, podstawy smali, rozszerzony przykład

Materiał uzupełniający do `SKILL.md`. Tabele poniżej to flagi realnie przydatne, ale rzadziej
potrzebne niż te w sekcji 4 głównego pliku — pełne `--help` obu narzędzi jest dłuższe, tu wybór
tego, co ma sens w pracy agenta Nexusa.

## Pozostałe flagi `apktool`

| Flaga | Działanie |
|---|---|
| `--ignore-raw-values` | Ignoruje surowe wartości atrybutów XML przy dekodowaniu (rzadkie przypadki niestandardowych zasobów). |
| `--match-original` | Utrzymuje pliki możliwie blisko oryginału — ale **uniemożliwia** późniejsze `apktool b` (dekodowanie „tylko do podglądu", nie do modyfikacji). |
| `--no-assets` | Nie dekoduje katalogu `assets/` (pliki surowe dołączone do APK poza systemem zasobów Androida) — szybciej, gdy assets nieistotne. |
| `--no-debug-info` | Nie dołącza informacji debugowania (`.line`, `.local`, `.param`) do smali — krótszy, mniej czytelny do śledzenia zmiennych, ale szybszy. |
| `--res-resolve-mode default\|greedy\|lazy` | Strategia rozwiązywania konfliktów nazw zasobów przy dekodowaniu — `greedy`/`lazy` pomagają przy niestandardowo zbudowanych APK (np. po obfuskacji zasobów). |
| `-t, --frame-tag <tag>` | Sufiks pliku frameworka (do rozróżnienia wielu wersji frameworka w tym samym katalogu `-p`). |
| `-l, --lib <pakiet:plik>` | Wskazuje bibliotekę współdzieloną (Android App Bundle/dynamic feature) potrzebną do pełnego dekodowania — powtarzalne dla wielu bibliotek. |
| `--net-sec-conf` | Dodaje do budowanego APK generyczny plik konfiguracji bezpieczeństwa sieciowego (Network Security Configuration) — przydatne przy budowaniu APK do testów na nowszym Androidzie, który domyślnie blokuje ruch HTTP. |
| `--copy-original` | Kopiuje oryginalny `AndroidManifest.xml` i `META-INF` (podpis) obok zdekodowanych — do porównań bajt-po-bajcie. |
| `apktool cf\|clean-frameworks [-a] [-p <katalog>]` | Czyści rozpakowane frameworki z katalogu `-p` (`-a` = wszystkie, niezależnie od tagu) — porządkowanie po testach. |
| `apktool if\|install-framework plik.apk [-t tag] [-p katalog]` | Instaluje framework spoza wbudowanego zastępczego — potrzebne dla APK systemowych/vendorskich z własnymi zasobami OEM (np. `com.android.systemui` konkretnego producenta telefonu). |

## Pozostałe flagi `jadx`

| Flaga | Działanie |
|---|---|
| `--mappings-path <plik/katalog>` | Wczytuje mapowanie deobfuskacji (formaty Tiny, Tiny v2, Enigma) — przywraca oryginalne nazwy, jeśli klient dostarczył mapping (np. z własnego procesu budowania z ProGuard/R8). |
| `--mappings-mode read\|read-and-autosave-every-change\|read-and-autosave-before-closing\|ignore` | Jak traktować plik mappingu (tylko odczyt vs. automatyczny zapis zmian). |
| `--deobf-whitelist "pakiet.*"` | Wyklucza wskazane klasy/pakiety z deobfuskacji (domyślnie wyklucza m.in. `android.support.*`). |
| `--rename-flags case,valid,printable\|none\|all` | Naprawia problemy z nazwami (wielkość liter, znaki niedozwolone w Javie, znaki niedrukowalne) — `none` wyłącza wszystkie naprawy, `all` (domyślne) włącza wszystkie. |
| `--integer-format auto\|decimal\|hexadecimal` | Format zapisu liczb całkowitych w wygenerowanym kodzie. |
| `--cfg` / `--raw-cfg` | Zapisuje graf przepływu sterowania (control flow graph) metod do plików `.dot` (do wizualizacji `dot`/Graphviz z rejestru programu). |
| `--call-graph dot\|json` | Zapisuje graf wywołań całej aplikacji — użyteczne do mapowania, co z czym się komunikuje, bez czytania każdej klasy z osobna. |
| `--comments-level error\|warn\|info\|debug\|user-only\|none` | Poziom komentarzy `/* JADX WARNING */` itp. wstawianych w kod — `none` daje najczystszy wynik do dalszego przetwarzania automatycznego. |
| `--log-level quiet\|progress\|error\|warn\|info\|debug` | Szczegółowość logu (osobno od poziomu komentarzy w kodzie). |
| `--print-files` | Wypisuje ścieżki configu/cache/temp faktycznie używane — pierwszy krok diagnostyki problemów z zapisem w piaskownicy (patrz `SKILL.md`, sekcja 3, punkt 3). |
| `-Pdex-input.verify-checksum=no` | Wyłącza weryfikację sumy kontrolnej pliku DEX (przydatne dla ręcznie sklejonych/zmodyfikowanych plików DEX, jak w przepisie budowy testowego APK). |
| `-Psmali-input.api-level=<N>` | Poziom API Androida przy wczytywaniu **surowych plików `.smali`** jako wejścia — tak, `jadx` potrafi przyjąć smali jako input, nie tylko DEX/APK/JAR/class. |

### Zmienne środowiskowe `jadx`

| Zmienna | Działanie |
|---|---|
| `JADX_CONFIG_DIR` | Nadpisuje katalog konfiguracji (domyślnie `~/.config/jadx`). |
| `JADX_CACHE_DIR` | Nadpisuje katalog pamięci podręcznej (domyślnie `$XDG_CACHE_HOME/jadx` albo `~/.cache/jadx`). |
| `JADX_TMP_DIR` | Nadpisuje katalog tymczasowy (domyślnie `/tmp`). |
| `JADX_ZIP_MAX_ENTRIES_COUNT` | Maksymalna liczba wpisów w archiwum ZIP/APK akceptowana przez jadx (domyślnie 100 000) — zabezpieczenie przed „zip bombami"; przy analizie bardzo dużych/złośliwych plików może wymagać podniesienia. |
| `JADX_DISABLE_ZIP_SECURITY` / `JADX_DISABLE_XML_SECURITY` | Wyłączają odpowiednie kontrole bezpieczeństwa — używać rozważnie, tylko dla zaufanego materiału testowego, nigdy jako domyślne ustawienie przy pracy z nieznanym plikiem klienta. |

## Podstawy odczytu smali (gdy `jadx` nie poradzi sobie z fragmentem)

`apktool d` dekoduje DEX do **smali** — czytelnego asemblera dla maszyny wirtualnej Dalvik/ART.
`jadx` zwykle jest wygodniejszy (prawdziwa Java), ale bywają fragmenty (silnie zoptymalizowany
kod, niestandardowe konstrukcje), których `jadx` nie zdekompiluje poprawnie (`--show-bad-code`) —
wtedy smali z `apktool` jest ostatnią deską ratunku, bo odzwierciedla bajtkod 1:1.

Elementy podstawowej składni (plik `.smali` odpowiada jednej klasie):
```smali
.class public Lpl/danaco/testowy/GlownaAktywnosc;   # nazwa klasy w notacji JVM (L...;)
.super Ljava/lang/Object;                            # klasa nadrzędna
.source "GlownaAktywnosc.java"                       # nazwa oryginalnego pliku źródłowego

.field private licznik:I                             # pole int (I = int, w typach JVM)

.method public constructor <init>()V                 # konstruktor, V = void (brak zwracanej wartości)
    .locals 1                                        # liczba rejestrów lokalnych użytych w metodzie
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V # wywołanie konstruktora nadklasy; p0 = "this"
    const/4 v0, 0x0                                  # v0 = 0 (stała czterobitowa)
    iput v0, p0, Lpl/danaco/testowy/GlownaAktywnosc;->licznik:I  # this.licznik = v0
    return-void
.end method
```
Klucz do czytania: rejestry `p0, p1, ...` to parametry (p0 = `this` dla metod niestatycznych),
`v0, v1, ...` to zmienne lokalne; typy JVM to `I` (int), `J` (long), `Z` (boolean), `Ljava/lang/String;`
(referencja do klasy) itd.; `iput`/`iget` to zapis/odczyt pola instancji, `invoke-direct`/
`invoke-virtual`/`invoke-static` to warianty wywołania metody zależne od jej rodzaju. Do
systematycznej nauki pełnej składni: dokumentacja formatu bajtkodu Dalvik (poza zakresem tego
skilla) — w praktyce agent Nexusa najczęściej potrzebuje rozpoznać **wywołania** (`invoke-*`,
nazwa metody i klasy w argumencie) i **stałe** (`const-string`, `const/4`), żeby zrozumieć co
robi fragment, bez pełnej rekonstrukcji logiki na poziomie smali — do tego zwykle wystarczy sam
`jadx` na tej samej klasie jako punkt odniesienia.

## Rozszerzony przykład: APK z wieloma zasobami i drugą aktywnością

Rozwinięcie przepisu z `SKILL.md` sekcja 5, gdy potrzebny materiał testowy bliższy realnej
aplikacji (więcej niż jeden string, więcej niż jedna klasa):

```bash
mkdir -p res/values res/layout
cat > res/values/strings.xml << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="nazwa_aplikacji">Testowy Nexus</string>
    <string name="etykieta_przycisku">Kliknij mnie</string>
</resources>
EOF
cat > res/layout/main.xml << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:orientation="vertical" android:layout_width="match_parent" android:layout_height="match_parent">
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="@string/etykieta_przycisku" />
</LinearLayout>
EOF
# Kompilacja wielu klas na raz (np. GlownaAktywnosc.java + DrugaKlasa.java w tym samym katalogu)
"$BT/d8" --output . klasy/pl/danaco/testowy/*.class
```
`aapt2 link` z wieloma plikami `.flat` (`skompilowane/*.flat`) i wieloma zasobami działa dokładnie
tak samo jak w podstawowym przepisie — `aapt2` sam dowiąże wszystkie odwołania między `strings.xml`,
`main.xml` i wygenerowanym `R` (widocznym potem w wyniku `jadx` jako `R.java` z zagnieżdżonymi
klasami `string`, `layout` itd.).
