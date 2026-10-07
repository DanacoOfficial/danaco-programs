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
