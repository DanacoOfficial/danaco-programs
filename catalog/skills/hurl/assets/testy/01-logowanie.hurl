# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: assets/testy/01-logowanie.hurl
# Logowanie: poprawne dane → token; złe hasło → 401 problem+json; brak tokenu → 401.
POST {{baza}}/api/logowanie
{
  "email": "{{login}}",
  "haslo": "{{haslo}}"
}
HTTP 200
[Captures]
token: jsonpath "$.token" redact
[Asserts]
header "Content-Type" startsWith "application/json"
jsonpath "$.token" matches /^[0-9a-f]{32}$/
jsonpath "$.wygasa_za" isInteger
jsonpath "$.wygasa_za" >= 600

GET {{baza}}/api/profil
Authorization: Bearer {{token}}
HTTP 200
[Asserts]
jsonpath "$.email" == "{{login}}"

POST {{baza}}/api/logowanie
{"email": "{{login}}", "haslo": "zle"}
HTTP 401
[Asserts]
header "Content-Type" startsWith "application/problem+json"
jsonpath "$.status" == 401
jsonpath "$.title" exists
jsonpath "$.token" not exists

GET {{baza}}/api/profil
HTTP 401

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `assets/testy/01-logowanie.hurl`
