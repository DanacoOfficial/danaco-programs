---
skill: newman
danaco-id: danaco-id-1040
program: newman
plik: references/budowa-kolekcji.md
temat: "Budowa kolekcji Postmana v2.1: foldery, skrypty test i prerequest, asercje schematu, uwierzytelnienie"
---

# Budowa kolekcji

## Kiedy czytać ten plik

Gdy piszesz kolekcję od zera, poprawiasz cudzą albo asercja nie robi tego, co miała.

## Szkielet

Wzorcową kolekcję generuje `scripts/kolekcja-probna.py`; to najkrótsza droga do poprawnej struktury.

- `info.schema` = `https://schema.getpostman.com/json/collection/v2.1.0/collection.json`.
- `item` zagnieżdżone to foldery; kolejność wykonania to kolejność w pliku.
- `variable` to zmienne kolekcji (np. `baseUrl`); środowisko to osobny plik `{"name":"lokalne","values":[{"key":"ilosc","value":"2","enabled":true}]}`.
- Scenariusz buduje się przekazywaniem wartości: test pierwszego żądania zapisuje `pm.environment.set('pierwszyId', ...)`, następne żądanie używa `{{pierwszyId}}`.

## Asercje, które łapią realne zmiany

```javascript
pm.test('status 201', () => pm.response.to.have.status(201));
pm.test('czas poniżej 500 ms', () => pm.expect(pm.response.responseTime).to.be.below(500));
const schemat = {type: 'array', items: {type: 'object', required: ['id', 'nazwa', 'cena'],
  properties: {id: {type: 'integer'}, nazwa: {type: 'string'}, cena: {type: 'number'}}}};
pm.test('zgodne ze schematem', () => pm.response.to.have.jsonSchema(schemat));
```

Sam status 200 nie wykryje usuniętego albo przemianowanego pola. Asercja `jsonSchema` wskazuje, którego pola brakuje w którym elemencie. Schemat trzymaj w zmiennej kolekcji, gdy używa go wiele żądań.

## Skrypt przed żądaniem i uwierzytelnienie

```javascript
pm.request.headers.add({key: 'X-Id-Zadania', value: pm.variables.replaceIn('{{$guid}}')});
pm.environment.set('start', Date.now());
```

Uwierzytelnienie Bearer w żądaniu: `"auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{token}}", "type": "string"}]}`, a wartość tokenu podawaj `--env-var "token=$TOKEN_API"` z zmiennej CI. Skrypt na poziomie kolekcji wykonuje się przed każdym żądaniem.

## Błędy budowy

- Literówka w nazwie folderu w `--folder` kończy przebieg kodem 1 z komunikatem `Unable to find a folder or request`; nazwa dokładnie jak w kolekcji.
- Uruchomienie jednego folderu bez żądania, które ustawia zmienną, wysyła `{{zmienna}}` dosłownie i zwykle kończy się 400.
- Kolekcja z zewnątrz może zawierać skrypty `exec`; przeczytaj je przed uruchomieniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `newman` · danaco-id-1040 · plik `references/budowa-kolekcji.md`
