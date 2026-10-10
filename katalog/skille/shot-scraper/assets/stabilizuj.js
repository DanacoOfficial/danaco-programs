// skill: shot-scraper · danaco-id: danaco-id-1103 · program: shot-scraper · plik: assets/stabilizuj.js
// Ujednolica stronę przed zrzutem do porównań: bez animacji i kursora, bez banerów cookie, ukryte dane zmienne, obrazy bez leniwego ładowania.
const styl = document.createElement('style');
styl.textContent = `*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}
#cookie,[id*="cookie" i],[class*="cookie" i]{display:none!important}
[data-zmienne],#czas{visibility:hidden!important}`;
document.head.appendChild(styl);
document.querySelectorAll('img[loading="lazy"]').forEach((obraz) => { obraz.loading = 'eager'; });
window.scrollTo(0, 0);
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
