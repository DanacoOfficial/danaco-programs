-- Polskie cudzysłowy: „…” (zewnętrzne) i «…» (wewnętrzne) zamiast angielskich “…” ‘…’
function Quoted(el)
  local otw, zam = '„', '”'
  if el.quotetype == 'SingleQuote' then otw, zam = '«', '»' end
  local wynik = pandoc.Inlines{pandoc.Str(otw)}
  wynik:extend(el.content)
  wynik:insert(pandoc.Str(zam))
  return wynik
end
