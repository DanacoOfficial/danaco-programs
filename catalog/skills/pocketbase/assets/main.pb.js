// skill: pocketbase · danaco-id: danaco-id-1097 · program: pocketbase · plik: assets/main.pb.js
/// <reference path="../pb_data/types.d.ts" />
onRecordCreateRequest((e) => {
  if (e.record.getString("tytul").length < 3) {
    throw new BadRequestError("Tytuł musi mieć co najmniej 3 znaki.");
  }
  e.next();
}, "notatki");

routerAdd("GET", "/api/statystyka/publiczna", (e) => {
  return e.json(200, { notatek: e.app.countRecords("notatki") });
});

routerAdd("GET", "/api/statystyka/chroniona", (e) => {
  return e.json(200, { notatek: e.app.countRecords("notatki") });
}, $apis.requireSuperuserAuth());
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
