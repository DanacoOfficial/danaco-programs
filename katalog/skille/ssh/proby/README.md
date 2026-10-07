Testy tego skilla uzyly tymczasowego, izolowanego sshd na porcie 2222 (wlasne klucze testowe,
wlasny authorized_keys, poza produkcyjnym sshd serwera na porcie 22) oraz osobnego testu tunelu
CONNECT wobec github.com (prawdziwe uwierzytelnienie SSH przez tunel nc -X connect). Wszystkie
klucze testowe i pliki tymczasowe zostaly usuniete po zakonczeniu testow - wyniki opisane w
SKILL.md (rozdzial 2.3 i rozdzial 4). Skrypt scripts/mini-posrednik-testowy.py to minimalny
posrednik HTTP CONNECT uzyty do zasymulowania mechanizmu posrednik_sieci.py serwera Nexus.
