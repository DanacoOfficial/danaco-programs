---
skill: dlv
danaco-id: danaco-id-0692
program: dlv
plik: references/headless-and-panic.md
temat: "Delve headless i JSON-RPC, zatrzymanie na panice, set i call, skrypt startowy --init"
---

# dlv — headless, JSON-RPC i panika

## Kiedy czytać ten plik

Gdy debugowanie ma być sterowane programem (skrypt, agent), gdy program kończy się paniką albo gdy trzeba
zmienić wartość lub wywołać funkcję w zatrzymanym programie.

## Skrypt startowy zamiast stdin

```bash
printf 'break main.suma\ncontinue\nprint len(p)\nexit\n' > init.txt
TERM=dumb dlv debug --init init.txt --allow-non-terminal-interactive=true . < /dev/null
```

Wygodne, gdy stdin ma trafić do programu (`-r stdin:dane.txt`).

## Zmiana wartości i wywołanie funkcji

```text
break rabat.go:8
continue
set rabat = 5
print rabat
call rabat.PoRabacie(100, 5)
exit
```

`call` funkcji, w której stoi pułapka, zatrzymuje się na tej pułapce w nowej gorutynie — najpierw `clear N`.
`call` wykonuje prawdziwy kod z efektami ubocznymi (pliki, sieć).

## Panika

Delve ma z góry pułapki `runtime-fatal-throw` i `unrecovered-panic` (z wydrukiem `runtime.curg._panic.arg`).
Po `continue` program zatrzymuje się na panice; `stack` pokazuje ramki, a kod programu zaczyna się poniżej
ramek runtime (zwykle od 3):

```text
continue
stack
frame 3 args
frame 4 locals
exit
```

Przykład: dzielenie przez zero w `srednia` dla pustego slice'a — `frame 3 args` pokazał `x = []int len: 0`.

## Serwer headless

```bash
go build -gcflags='all=-N -l' -o "$TMPDIR/app-dbg" .
dlv exec "$TMPDIR/app-dbg" --headless --listen=127.0.0.1:40123 --api-version=2 \
  --accept-multiclient --log-dest="$TMPDIR/dlv-serwer.log" &
dlv connect 127.0.0.1:40123
```

Słuchaj tylko na `127.0.0.1`: serwer nie ma uwierzytelnienia, a `call` wykonuje dowolny kod w procesie.
Edytory łączą się przez `dlv dap`.

## JSON-RPC z Pythona

```python
import json, socket, itertools
s = socket.create_connection(("127.0.0.1", 40123)); f = s.makefile("rw"); ids = itertools.count(1)
def rpc(metoda, arg):
    f.write(json.dumps({"method": "RPCServer." + metoda, "params": [arg], "id": next(ids)}) + "\n"); f.flush()
    o = json.loads(f.readline())
    if o.get("error"): raise RuntimeError(o["error"])
    return o["result"]

rpc("CreateBreakpoint", {"Breakpoint": {"file": "/pełna/ścieżka/rabat/rabat.go", "line": 8, "Cond": "rabat == 20"}})
st = rpc("Command", {"name": "continue"})["State"]
scope = {"GoroutineID": -1, "Frame": 0}
cfg = {"FollowPointers": True, "MaxVariableRecurse": 1, "MaxStringLen": 64, "MaxArrayValues": 64, "MaxStructFields": -1}
print({a["name"]: a["value"] for a in rpc("ListFunctionArgs", {"Scope": scope, "Cfg": cfg})["Args"]})
print(rpc("Eval", {"Scope": scope, "Expr": "cena*rabat/100", "Cfg": cfg})["Variable"]["value"])
rpc("Detach", {"Kill": True})
```

- `params` to jednoelementowa tablica z obiektem (konwencja `net/rpc`); obiekt zamiast tablicy daje
  `cannot unmarshal object into Go value of type [1]interface {}`.
- Wznowienie: `Command` z `{"name": "continue"}` (także `next`, `step`, `stepOut`, `halt`); metody
  `RPCServer.Continue` nie ma.
- `file` pułapki musi być ścieżką bezwzględną.
- Inne metody: `GetVersion`, `ListLocalVars`, `Stacktrace`, `ListGoroutines`, `ListBreakpoints`, `ClearBreakpoint`, `Restart`.
- `Detach` z `Kill: true` kończy program i serwer; sprawdź potem, że nie został proces `dlv exec`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dlv` · danaco-id-0692 · plik `references/headless-and-panic.md`
