// skill: mitosis
// danaco-id: danaco-id-1092
// program: mitosis
// plik: scripts/sprawdz-cele.cjs
const fs = require("fs");
const path = require("path");
const { createRequire } = require("module");
const wymagaj = createRequire(process.cwd() + "/");
const ts = wymagaj("typescript");

const BRAK_NAZWY = 2304;
const MAKRA_VUE = ["defineProps", "defineEmits", "defineExpose", "withDefaults"];
const bledy = [];

function pliki(katalog, rozszerzenie) {
  if (!fs.existsSync(katalog)) return [];
  return fs.readdirSync(katalog).filter((n) => n.endsWith(rozszerzenie)).map((n) => path.join(katalog, n));
}

function wynik(cel, plik, blad) {
  console.log(`${blad ? "BŁĄD" : "ok"}\t${cel}\t${plik}${blad ? "\t" + blad : ""}`);
  if (blad) bledy.push(plik);
}

function niezdefiniowane(kod, nazwaPliku) {
  const opcje = { noEmit: true, jsx: ts.JsxEmit.Preserve, target: ts.ScriptTarget.ES2022, types: [], skipLibCheck: true };
  const host = ts.createCompilerHost(opcje);
  const pobierz = host.getSourceFile.bind(host);
  host.getSourceFile = (nazwa, jezyk, ...reszta) =>
    nazwa === nazwaPliku ? ts.createSourceFile(nazwa, kod, jezyk, true) : pobierz(nazwa, jezyk, ...reszta);
  host.fileExists = (nazwa) => nazwa === nazwaPliku || ts.sys.fileExists(nazwa);
  const program = ts.createProgram([nazwaPliku], opcje, host);
  const nazwy = program.getSemanticDiagnostics(program.getSourceFile(nazwaPliku))
    .filter((d) => d.code === BRAK_NAZWY)
    .map((d) => ts.flattenDiagnosticMessageText(d.messageText, " "))
    .filter((tekst) => !MAKRA_VUE.some((makro) => tekst.includes(`'${makro}'`)));
  return nazwy.length ? nazwy[0] : undefined;
}

const wyjscie = process.argv[2] || "output";

const sfc = wymagaj("@vue/compiler-sfc");
for (const plik of pliki(path.join(wyjscie, "vue", "src"), ".vue")) {
  const { descriptor, errors } = sfc.parse(fs.readFileSync(plik, "utf8"));
  let blad = errors[0] && errors[0].message;
  if (!blad) {
    const skrypt = sfc.compileScript(descriptor, { id: "k" });
    const szablon = sfc.compileTemplate({ source: descriptor.template.content, id: "k", filename: plik, compilerOptions: { bindingMetadata: skrypt.bindings, prefixIdentifiers: true } });
    blad = szablon.errors[0] && String(szablon.errors[0].message || szablon.errors[0]);
    blad = blad || niezdefiniowane(descriptor.scriptSetup.content, "skrypt.ts");
    const surowy = szablon.code.match(/_ctx\.([A-Za-z_]+)/g);
    blad = blad || (surowy ? `szablon odwołuje się do nieistniejącej nazwy ${surowy[0]}` : undefined);
  }
  wynik("vue", plik, blad);
}

const svelte = wymagaj("svelte/compiler");
for (const plik of pliki(path.join(wyjscie, "svelte", "src"), ".svelte")) {
  let blad;
  try {
    const kompilacja = svelte.compile(fs.readFileSync(plik, "utf8"), { filename: plik });
    const brak = kompilacja.warnings.find((w) => w.code === "missing-declaration");
    blad = brak && brak.message;
  } catch (e) {
    blad = e.message.split("\n")[0];
  }
  wynik("svelte", plik, blad);
}

for (const plik of pliki(path.join(wyjscie, "react", "src"), ".tsx")) {
  wynik("react", plik, niezdefiniowane(fs.readFileSync(plik, "utf8"), path.resolve(plik)));
}

process.exit(bledy.length ? 1 : 0);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `mitosis` · danaco-id-1092 · plik `scripts/sprawdz-cele.cjs`
