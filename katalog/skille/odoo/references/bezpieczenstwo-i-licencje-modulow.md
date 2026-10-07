# odoo — bezpieczeństwo poświadczeń, licencje modułów firm trzecich

## Poświadczenia API — takie samo traktowanie jak każdy inny sekret

Hasło administratora użyte w SKILL.md (przepis 4.9, `authenticate("baza_test", "admin", "admin",
{})`) to WYŁĄCZNIE wartość testowa tymczasowej instalacji izolowanej w piaskownicy — na REALNYM
wdrożeniu klienta, poświadczenia API (login + hasło albo klucz API wygenerowany w panelu Ustawienia)
wymagają dokładnie takiej samej ochrony jak każdy inny sekret omawiany w tej dokumentacji (baza
danych, SMTP `listmonk`, klucze `zap`): zmienna środowiskowa aplikacji integrującej się z Odoo,
nigdy zapisane wprost w kodzie źródłowym repozytorium klienta.

## Uprawnienia użytkownika API — zasada najmniejszego przywileju

Konto `admin` użyte w przepisach 4.9–4.11 ma PEŁNE uprawnienia administracyjne — wygodne do
szybkiego testu, ale NIEWŁAŚCIWE dla integracji produkcyjnej klienta. Dla realnej integracji
(np. synchronizacja zamówień ze sklepu zewnętrznego), właściwa praktyka to założenie DEDYKOWANEGO
użytkownika API w panelu Odoo z uprawnieniami OGRANICZONYMI do dokładnie tych modeli/operacji,
których integracja faktycznie potrzebuje (np. tylko `create`/`read` na `sale.order`, bez dostępu do
modułu księgowości) — ogranicza szkody w razie wycieku tego konkretnego klucza/hasła do zakresu
znacznie węższego niż cała instalacja.

## Moduły z OCA i innych źródeł zewnętrznych — due diligence licencyjne

Sekcja główna wspomina moduły OCA (Odoo Community Association) jako potrzebne dla KSeF/JPK — OCA to
DUŻE, aktywne repozytorium modułów społecznościowych, zwykle na licencji AGPL-3.0 (INNA niż LGPL-3.0
samego rdzenia Odoo Community, sekcja Licencja głównego pliku) — przed instalacją JAKIEGOKOLWIEK
modułu spoza oficjalnego rdzenia Odoo (OCA, dostawcy komercyjni, własne moduły napisane przez inną
firmę dla klienta wcześniej) zawsze sprawdź licencję TEGO KONKRETNEGO modułu — moduł AGPL
zainstalowany obok reszty instalacji LGPL nie "zaraża" całej instalacji AGPL automatycznie
(moduły Odoo są od siebie względnie niezależne pakietami Pythona), ale sam ten JEDEN moduł, jeśli
modyfikowany, podlega swoim własnym, bardziej restrykcyjnym warunkom AGPL.

## Dane osobowe w instalacji ERP — zakres znacznie szerszy niż `listmonk`

W przeciwieństwie do `listmonk` (adresy e-mail subskrybentów), pełna instalacja Odoo dla klienta
zwykle przechowuje ZNACZNIE szerszy zakres danych osobowych i biznesowych wrażliwych: dane
pracowników (moduł `hr`), dane finansowe klientów i kontrahentów (moduł `account`), historię zakupów
(moduł `sale`). Kopia zapasowa (`odoo db dump`, referencje "Wdrożenie produkcyjne" w tym pliku) i
dostęp do samej bazy PostgreSQL wymagają odpowiednio WYŻSZEGO poziomu ochrony niż przy prostszych
aplikacjach tej dokumentacji — traktuj każdą kopię/eksport danych z instalacji Odoo klienta jako
potencjalnie zawierającą pełny zakres danych osobowych podlegających RODO dla klienta europejskiego,
nie tylko pojedynczą kategorię danych (jak same adresy e-mail).
