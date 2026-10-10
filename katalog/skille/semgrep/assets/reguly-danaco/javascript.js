// skill: semgrep · danaco-id-0086 · program: semgrep · plik: assets/reguly-danaco/javascript.js
const msg = new URLSearchParams(location.search).get('msg');
// ruleid: danaco-innerhtml-zmienna
document.getElementById('info').innerHTML = msg;
// ruleid: danaco-innerhtml-zmienna
lista.insertAdjacentHTML('beforeend', '<li>' + msg + '</li>');
// ok: danaco-innerhtml-zmienna
document.getElementById('info').innerHTML = '<b>Stały tekst</b>';
// ok: danaco-innerhtml-zmienna
document.getElementById('info').innerHTML = DOMPurify.sanitize(msg);
// ok: danaco-innerhtml-zmienna
document.getElementById('info').textContent = msg;

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `semgrep` · danaco-id-0086 · plik `assets/reguly-danaco/javascript.js`
