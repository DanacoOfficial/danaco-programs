// skill: uvicorn
// danaco-id: danaco-id-0359
// program: uvicorn
// plik: scripts/obciazenie.js
import http from 'k6/http';

const WIRTUALNI_UZYTKOWNICY = 20;
const CZAS_TRWANIA = '5s';

export const options = { vus: WIRTUALNI_UZYTKOWNICY, duration: CZAS_TRWANIA };

export default function () {
  http.get(`http://127.0.0.1:${__ENV.PORT}${__ENV.SCIEZKA}`);
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `uvicorn` · danaco-id-0359 · plik `scripts/obciazenie.js`
