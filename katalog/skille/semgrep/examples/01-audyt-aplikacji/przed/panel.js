// Fragment frontu panelu: komunikat z adresu, kalkulator rabatu, eksport przez Node.
const komunikat = new URLSearchParams(location.search).get('msg');
document.getElementById('info').innerHTML = komunikat;

function rabat(wyrazenie) {
  return eval(wyrazenie);
}

const { exec } = require('child_process');
function eksportuj(nazwa) {
  exec(`zip -r /tmp/${nazwa}.zip dane/`, (e) => console.log(e));
}
const TOKEN = "ghp_1234567890abcdefghijklmnopqrstuvwxyzAB";
