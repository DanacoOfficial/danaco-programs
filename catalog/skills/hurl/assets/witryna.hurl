# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: assets/witryna.hurl
# Syntetyczna kontrola publicznej witryny klienta (po wdrożeniu, cyklicznie z crona/CI).
# Zmienne: domena (bez https://). Każdy wpis = jedna obietnica wobec klienta.

# 1. HTTP przekierowuje na HTTPS (stałe przekierowanie)
GET http://{{domena}}/
HTTP *
[Asserts]
status >= 301
status <= 308
header "Location" startsWith "https://"

# 2. Strona główna: certyfikat ważny > 14 dni, czas, typ, tytuł, nagłówki bezpieczeństwa
GET https://{{domena}}/
HTTP 200
[Asserts]
certificate "Expire-Date" daysAfterNow > 14
duration < 2000
header "Content-Type" startsWith "text/html"
xpath "string(//title)" not isEmpty
xpath "string(//html/@lang)" not isEmpty
header "Strict-Transport-Security" exists
header "X-Content-Type-Options" == "nosniff"

# 3. Nieistniejąca strona zwraca 404 (nie „miękkie 404” z kodem 200 – szkodzi SEO)
GET https://{{domena}}/nie-ma-takiej-strony-{{newUuid}}
HTTP 404

# 4. robots.txt dostępny
GET https://{{domena}}/robots.txt
HTTP 200
[Asserts]
header "Content-Type" startsWith "text/plain"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `assets/witryna.hurl`
