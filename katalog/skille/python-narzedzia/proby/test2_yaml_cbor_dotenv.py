import yaml, cbor2, io
data = {"projekt": "Nexus", "wersje": [1, 2, 3], "aktywny": True}
print("YAML:\n" + yaml.dump(data, allow_unicode=True))

buf = io.BytesIO()
cbor2.dump(data, buf)
raw = buf.getvalue()
print("CBOR bajtow:", len(raw))
back = cbor2.loads(raw)
print("odczyt zgodny:", back == data)

with open(".env.test", "w") as f:
    f.write("KLUCZ_PROBNY=wartosc123\n")
from dotenv import dotenv_values
vals = dotenv_values(".env.test")
print("dotenv:", dict(vals))
