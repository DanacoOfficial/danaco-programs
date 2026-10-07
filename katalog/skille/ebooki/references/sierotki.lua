-- Polskie „sierotki”: twarda spacja po jednoliterowych wyrazach (a i o u w z A I O U W Z)
-- i między liczbą a skrótem jednostki/roku (2026 r., 5 kg). Użycie: pandoc --lua-filter=sierotki.lua
local jednoliterowe = { a=true, i=true, o=true, u=true, w=true, z=true,
                        A=true, I=true, O=true, U=true, W=true, Z=true }
local skroty = { ["r."]=true, ["kg"]=true, ["km"]=true, ["zł"]=true, ["tys."]=true, ["mln"]=true,
                 ["s."]=true, ["%"]=true, ["m"]=true, ["cm"]=true, ["mm"]=true, ["g"]=true }
local NBSP = "\u{00A0}"

function Inlines(el)
  local i = 1
  while i <= #el - 2 do
    local a, sp, b = el[i], el[i + 1], el[i + 2]
    if a.t == "Str" and sp.t == "Space" and b.t == "Str" then
      local ostatnie = a.text:match(".*" .. NBSP .. "(.*)$") or a.text
      if jednoliterowe[ostatnie] or (ostatnie:match("^%d[%d,.]*$") and skroty[b.text]) then
        el[i] = pandoc.Str(a.text .. NBSP .. b.text)
        el:remove(i + 1); el:remove(i + 1)
        goto dalej
      end
    end
    i = i + 1
    ::dalej::
  end
  return el
end
