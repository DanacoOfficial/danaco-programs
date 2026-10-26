// skill: capacitor · danaco-id: danaco-id-1248 · program: capacitor · plik: assets/szablon-aplikacji/www/aplikacja.js
const wtyczki = window.Capacitor?.Plugins ?? {};
const natywna = Boolean(window.Capacitor?.isNativePlatform?.());

const wizyty = [
  { godzina: "08:30", miejsce: "Kamienica, Długa 14", opis: "Przegląd instalacji gazowej", zrobiona: true },
  { godzina: "10:30", miejsce: "Biurowiec Ratusz, III piętro", opis: "Wymiana czujników dymu", zrobiona: false },
  { godzina: "13:00", miejsce: "Szkoła nr 4, kotłownia", opis: "Pomiar ciągu kominowego", zrobiona: false },
  { godzina: "15:45", miejsce: "Hala Magna, wejście D", opis: "Odbiór po remoncie", zrobiona: false },
];

const odczytaj = (klucz, domyslna) => {
  try { return JSON.parse(localStorage.getItem(klucz)) ?? domyslna; } catch { return domyslna; }
};
const zapisz = (klucz, wartosc) => {
  try { localStorage.setItem(klucz, JSON.stringify(wartosc)); } catch { /* pamięć niedostępna: stan trwa do zamknięcia */ }
};

let karta = "dzis";
let zdjecia = odczytaj("zdjecia", []);
const ekran = document.getElementById("ekran");
const komunikat = document.getElementById("komunikat");
let zegarKomunikatu;

function powiedz(tekst) {
  komunikat.textContent = tekst;
  komunikat.hidden = false;
  clearTimeout(zegarKomunikatu);
  zegarKomunikatu = setTimeout(() => { komunikat.hidden = true; }, 3200);
}

const dataDzis = new Intl.DateTimeFormat("pl-PL", { weekday: "long", day: "numeric", month: "long" }).format(new Date());

function rysujDzis() {
  const nastepna = wizyty.findIndex((w) => !w.zrobiona);
  const pozostalo = wizyty.filter((w) => !w.zrobiona).length;
  const wiersze = wizyty.map((w, i) => `
    <li class="wizyta${w.zrobiona ? " zrobiona" : ""}${i === nastepna ? " nastepna" : ""}">
      <span class="godzina">${w.godzina}</span>
      <div class="tresc">
        <h2>${w.miejsce}</h2>
        <p>${w.opis}</p>
        ${i === nastepna ? `<div class="akcje">
          <button class="przycisk" data-akcja="zdjecie">Dodaj zdjęcie</button>
          <button class="przycisk drugi" data-akcja="przypomnij">Przypomnij</button>
        </div>` : ""}
      </div>
    </li>`).join("");
  ekran.innerHTML = `
    <p class="data">${dataDzis}</p>
    <h1>Zostało <em>${pozostalo}</em> z ${wizyty.length} wizyt</h1>
    <ol class="os">${wiersze}</ol>`;
}

function rysujZdjecia() {
  ekran.innerHTML = `<p class="data">Zdjęcia z wizyt</p><h1>${zdjecia.length ? `${zdjecia.length} zdjęć` : "Brak zdjęć"}</h1>` +
    (zdjecia.length
      ? `<div class="siatka">${zdjecia.map((adres) => `<img src="${adres}" alt="Zdjęcie z wizyty" width="120" height="120">`).join("")}</div>`
      : `<p class="pusty">Zdjęcia dodane przy wizycie pojawią się tutaj.</p>`);
}

function rysujEksport() {
  ekran.innerHTML = `<p class="data">Dziennik</p><h1>Eksport dnia</h1>
    <p class="pusty">Zapisze plik z listą wizyt i liczbą zdjęć w pamięci aplikacji.</p>
    <div class="akcje"><button class="przycisk" data-akcja="eksport">Zapisz plik</button></div>`;
}

function rysuj() {
  ({ dzis: rysujDzis, zdjecia: rysujZdjecia, eksport: rysujEksport })[karta]();
  document.querySelectorAll(".pasek button").forEach((przycisk) => {
    if (przycisk.dataset.karta === karta) przycisk.setAttribute("aria-current", "page");
    else przycisk.removeAttribute("aria-current");
  });
}

async function dodajZdjecie() {
  try {
    if (!natywna) { powiedz("Aparat działa w aplikacji na telefonie."); return; }
    const wynik = await wtyczki.Camera.getPhoto({ quality: 80, resultType: "uri", source: "CAMERA" });
    zdjecia = [wynik.webPath, ...zdjecia];
    zapisz("zdjecia", zdjecia);
    powiedz("Zdjęcie dodane do wizyty.");
  } catch (blad) {
    if (!/cancel/i.test(String(blad?.message))) powiedz("Nie udało się zrobić zdjęcia. Sprawdź zgodę na aparat.");
  }
}

async function przypomnij() {
  if (!natywna) { powiedz("Przypomnienia działają w aplikacji na telefonie."); return; }
  try {
    const zgoda = await wtyczki.LocalNotifications.requestPermissions();
    if (zgoda.display !== "granted") { powiedz("Włącz powiadomienia w ustawieniach telefonu."); return; }
    await wtyczki.LocalNotifications.schedule({ notifications: [{
      id: 1, title: "Następna wizyta", body: "Biurowiec Ratusz, III piętro",
      schedule: { at: new Date(Date.now() + 10 * 60 * 1000), allowWhileIdle: true },
    }] });
    powiedz("Przypomnę za 10 minut.");
  } catch {
    powiedz("Nie udało się ustawić przypomnienia.");
  }
}

async function eksportuj() {
  const tresc = wizyty.map((w) => `${w.godzina}\t${w.miejsce}\t${w.opis}`).join("\n") + `\nZdjęć: ${zdjecia.length}\n`;
  if (!natywna) { powiedz("Zapis pliku działa w aplikacji na telefonie."); return; }
  try {
    await wtyczki.Filesystem.writeFile({ path: "dziennik.txt", data: tresc, directory: "DATA", encoding: "utf8" });
    powiedz("Plik dziennik.txt zapisany w pamięci aplikacji.");
  } catch {
    powiedz("Nie udało się zapisać pliku.");
  }
}

const akcje = { zdjecie: dodajZdjecie, przypomnij, eksport: eksportuj };

document.addEventListener("click", (zdarzenie) => {
  const cel = zdarzenie.target.closest("button");
  if (!cel) return;
  if (cel.dataset.karta) { karta = cel.dataset.karta; rysuj(); }
  else if (cel.dataset.akcja) akcje[cel.dataset.akcja]();
});

wtyczki.App?.addListener("backButton", () => {
  if (karta !== "dzis") { karta = "dzis"; rysuj(); } else wtyczki.App.exitApp();
});

rysuj();
requestAnimationFrame(() => wtyczki.SplashScreen?.hide());
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `capacitor` · danaco-id-1248 · plik `assets/szablon-aplikacji/www/aplikacja.js`
