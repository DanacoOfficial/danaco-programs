// skill: hyperframes
// danaco-id: danaco-id-1139
// program: hyperframes
// plik: assets/ruch-tytulu.js
// Trzy kierunki odsłonięcia tytułu (a: przesuw światła, b: kolaps i rozjazd, c: uderzenie z wstrząsem kamery).
// Wspólny kod dla zwiastun-30s.html i warianty-tytulu.html; wymaga elementów #tytul-tekst, #linia-g, #linia-d, #blysk, #kamera.
window.budujTytul = function (tl, t0, wariant) {
  const tekst = document.getElementById("tytul-tekst");
  const calosc = tekst.textContent.trim();
  const slowa = calosc.split(/\s+/);
  tekst.textContent = "";
  const spany = slowa.map((s, i) => {
    const el = document.createElement("span");
    el.className = "slowo";
    el.textContent = s;
    if (i < slowa.length - 1) el.style.marginRight = "0.32em";
    tekst.appendChild(el);
    return el;
  });
  tl.fromTo("#linia-g", { scaleX: 0 }, { scaleX: 1, duration: 1.4, ease: "expo.out" }, t0);
  tl.fromTo("#linia-d", { scaleX: 0 }, { scaleX: 1, duration: 1.4, ease: "expo.out" }, t0 + 0.15);

  if (wariant === "b") {
    tl.fromTo(tekst, { opacity: 0, letterSpacing: "-0.42em", filter: "blur(22px)" },
      { opacity: 1, letterSpacing: "0.06em", filter: "blur(0px)", duration: 2.2, ease: "power3.out" }, t0 + 0.2);
    tl.fromTo("#blysk", { opacity: 0 }, { opacity: 0.35, duration: 0.12, ease: "none", immediateRender: false }, t0 + 0.2);
    tl.to("#blysk", { opacity: 0, duration: 0.6, ease: "power2.out" }, t0 + 0.32);
  } else if (wariant === "c") {
    const wstrzas = [[14, -9], [-11, 7], [8, -5], [-5, 3], [2, -1], [0, 0]];
    spany.forEach((el, i) => {
      const t = t0 + 0.3 + i * 0.55;
      tl.fromTo(el, { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.16, ease: "expo.out" }, t);
      tl.fromTo("#blysk", { opacity: 0.7 }, { opacity: 0, duration: 0.35, ease: "power2.out", immediateRender: false }, t);
      wstrzas.forEach(([x, y], k) => tl.to("#kamera", { x, y, duration: 0.05, ease: "none" }, t + k * 0.05));
    });
  } else {
    tekst.textContent = calosc;
    tekst.classList.add("metal");
    tl.fromTo(tekst, { opacity: 0, letterSpacing: "0.16em" }, { opacity: 1, letterSpacing: "0.1em", duration: 2.6, ease: "power2.out" }, t0 + 0.2);
    tl.fromTo(tekst, { backgroundPosition: "100% 0" }, { backgroundPosition: "0% 0", duration: 2.4, ease: "sine.inOut" }, t0 + 0.4);
  }
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `hyperframes` · danaco-id-1139 · plik `assets/ruch-tytulu.js`
