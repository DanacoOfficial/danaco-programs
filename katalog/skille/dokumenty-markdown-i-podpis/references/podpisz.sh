#!/bin/bash
# Użycie: bash podpisz.sh wejscie.pdf wyjscie.pdf  (w katalogu: podpis.p12, haslo.txt z prawami 600)
# TSA=http://timestamp.digicert.com bash podpisz.sh … – podpis ze znacznikiem czasu (PAdES B-T)
# podpis PAdES; hasło PKCS#12 z pliku (bez wypisywania)
pyhanko sign addsig --use-pades --field 1/400,40,560,90/PodpisWykonawcy --name "Jan Testowy" --reason "Akceptacja umowy" --location "Warszawa" ${TSA:+--timestamp-url $TSA} pkcs12 --passfile haslo.txt "$1" "$2" podpis.p12
