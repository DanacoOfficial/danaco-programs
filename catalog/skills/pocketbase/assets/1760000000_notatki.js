// skill: pocketbase · danaco-id: danaco-id-1097 · program: pocketbase · plik: assets/1760000000_notatki.js
/// <reference path="../pb_data/types.d.ts" />
migrate((app) => {
  const notatki = new Collection({
    type: "base",
    name: "notatki",
    fields: [
      { name: "tytul", type: "text", required: true, max: 200 },
      { name: "pilne", type: "bool" },
      { name: "utworzono", type: "autodate", onCreate: true },
    ],
    listRule: "",
    viewRule: "",
    createRule: "",
    updateRule: null,
    deleteRule: null,
  });
  app.save(notatki);
}, (app) => {
  app.delete(app.findCollectionByNameOrId("notatki"));
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
