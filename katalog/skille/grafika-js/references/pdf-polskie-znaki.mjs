// PDF z polskimi znakami w pdf-lib: czcionki standardowe (Helvetica) kodują tylko WinAnsi
// i rzucają „WinAnsi cannot encode "ż"”. Trzeba osadzić własny krój przez fontkit.
// W node_modules grafiki nie ma @pdf-lib/fontkit - działa fontkit z instalacji hyperframes,
// ale TYLKO z subset:false (subset:true -> „this.subset.encodeStream is not a function”).
// Sprawdzone 01.10.2026: PDF 36 285 B, pdftotext zwraca „Zażółć gęślą jaźń”.
import fs from 'fs';
import { PDFDocument, rgb } from 'pdf-lib';
const fontkit = (await import('/danaco-nexus/danaco-programs/wideo/hyperframes/program/node_modules/fontkit/dist/main.cjs')).default;

const [tekst = 'Zażółć gęślą jaźń', wyjscie = 'dokument.pdf'] = process.argv.slice(2);
const doc = await PDFDocument.create();
doc.registerFontkit(fontkit);
const kroj = await doc.embedFont(
  fs.readFileSync('/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/Satoshi-Regular.otf'), { subset: false });
const strona = doc.addPage([595.28, 841.89]); // A4 w punktach
strona.drawText(tekst, { x: 56, y: 770, size: 14, font: kroj, color: rgb(0.07, 0.07, 0.16) });
doc.setTitle(tekst); doc.setLanguage('pl-PL');
fs.writeFileSync(wyjscie, await doc.save());
console.log(`${wyjscie}: zapisano`);
