-- skill: darktable
-- danaco-id: danaco-id-0956
-- program: darktable
-- plik: assets/spis-biblioteki.lua
-- Wypisuje do pliku z DT_WYNIK wersję darktable, liczbę zdjęć w bibliotece i ich wymiary z ocenami.
local dt = require "darktable"
local sciezka = os.getenv("DT_WYNIK") or "spis.txt"
local tymczasowy = sciezka .. ".tmp"
local plik = assert(io.open(tymczasowy, "w"))
plik:write("wersja ", dt.configuration.version, "\n")
plik:write("zdjecia ", #dt.database, "\n")
for _, zdjecie in ipairs(dt.database) do
  plik:write(zdjecie.filename, " ", zdjecie.width, "x", zdjecie.height, " ocena ", zdjecie.rating, "\n")
end
plik:close()
os.rename(tymczasowy, sciezka)
-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `darktable` · danaco-id-0956 · plik `assets/spis-biblioteki.lua`
