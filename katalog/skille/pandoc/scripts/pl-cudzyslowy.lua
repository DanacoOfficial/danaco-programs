-- skill: pandoc
-- danaco-id: danaco-id-0427
-- program: pandoc
-- plik: scripts/pl-cudzyslowy.lua
-- Polskie cudzysłowy „…” (zewnętrzne) i «…» (wewnętrzne) zamiast angielskich “…” i ‘…’,
-- bo pandoc zapisuje element Quoted według reguł angielskich także przy lang: pl-PL.
function Quoted(el)
  local otw, zam = '„', '”'
  if el.quotetype == 'SingleQuote' then otw, zam = '«', '»' end
  local wynik = pandoc.Inlines{pandoc.Str(otw)}
  wynik:extend(el.content)
  wynik:insert(pandoc.Str(zam))
  return wynik
end

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `pandoc` · danaco-id-0427 · plik `scripts/pl-cudzyslowy.lua`
