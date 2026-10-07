"""_brand.yml (Posit brand.yml) → tokeny W3C DTCG (JSON) dla style-dictionary / Figmy / Penpota.
Użycie: python-brand-yml brand2dtcg.py _brand.yml tokeny.json
Warstwy: color.palette.* (prymitywy) → color.role.* (semantyka, referencje {color.palette.x}).
Sprawdzone 02.10.2026 (brand_yml w środowisku python-brand-yml)."""
import json, sys
from brand_yml import Brand
from ruamel.yaml import YAML
b = Brand.from_yaml(sys.argv[1])                 # walidacja całego pliku (Pydantic)
surowe = YAML(typ="safe").load(open(sys.argv[1]))  # role w surowej postaci, żeby zachować odwołania do palety
t = {"color": {"palette": {}, "role": {}}}
pal = (b.color.palette or {}) if b.color else {}
for k, v in pal.items():
    t["color"]["palette"][k] = {"$type": "color", "$value": str(v)}
if b.color:
    for rola, v in (surowe.get("color") or {}).items():
        if rola == "palette": continue
        v = str(v)
        t["color"]["role"][rola] = {"$type": "color", "$value": "{color.palette.%s}" % v if v in pal else v}
ty = b.typography
if ty:
    t["font"] = {}
    for nazwa in ("base", "headings", "monospace"):
        o = getattr(ty, nazwa, None)
        if o is None: continue
        d = o.model_dump(exclude_none=True, by_alias=True)
        grupa = t["font"][nazwa] = {}
        if "family" in d: grupa["family"] = {"$type": "fontFamily", "$value": d["family"]}
        if "size" in d: grupa["size"] = {"$type": "dimension", "$value": str(d["size"])}
        if "weight" in d: grupa["weight"] = {"$type": "fontWeight", "$value": d["weight"]}
        if "line-height" in d or "line_height" in d:
            grupa["lineHeight"] = {"$type": "number", "$value": d.get("line-height", d.get("line_height"))}
json.dump(t, open(sys.argv[2], "w"), ensure_ascii=False, indent=2)
print(f"{sys.argv[2]}: {len(t['color']['palette'])} kolorów palety, {len(t['color']['role'])} ról")
