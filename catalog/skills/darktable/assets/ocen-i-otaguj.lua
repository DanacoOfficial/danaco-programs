-- skill: darktable
-- danaco-id: danaco-id-0956
-- program: darktable
-- plik: assets/ocen-i-otaguj.lua
-- Nadaje wszystkim zdjęciom biblioteki ocenę DT_OCENA i znacznik DT_TAG (darktable sam zapisuje je do XMP obok
-- zdjęć) i zapisuje raport do DT_WYNIK przez plik tymczasowy, bo skrypt sesji czeka na gotowy plik.
local dt = require "darktable"
local ocena = tonumber(os.getenv("DT_OCENA") or "3")
local tag = dt.tags.create(os.getenv("DT_TAG") or "klient|wybor")
local sciezka = os.getenv("DT_WYNIK") or "oceny.txt"
local plik = assert(io.open(sciezka .. ".tmp", "w"))
for _, zdjecie in ipairs(dt.database) do
  zdjecie.rating = ocena
  dt.tags.attach(tag, zdjecie)
  plik:write(zdjecie.filename, " ocena ", zdjecie.rating, " tag ", tostring(tag), "\n")
end
plik:close()
os.rename(sciezka .. ".tmp", sciezka)
-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `darktable` · danaco-id-0956 · plik `assets/ocen-i-otaguj.lua`
