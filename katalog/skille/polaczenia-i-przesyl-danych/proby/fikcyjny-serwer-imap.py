#!/usr/bin/env python3
"""Fikcyjny, minimalny serwer IMAP do testow imapsync bez dostepu do prawdziwej
skrzynki. Wysyla banner powitalny IMAP4rev1, a potem zawsze odrzuca ("* BAD").
UWAGA (pulapka potwierdzona testem): imapsync przed wlasciwym polaczeniem robi
DODATKOWA probe SSL na tym samym porcie ("Probing imap ssl on host ..."), wiec
per host zuzywa co najmniej DWA polaczenia TCP, nie jedno. Serwer testowy musi
obslugiwac odpowiednio wiecej accept() niz liczba hostow, inaczej realne
polaczenie logowania dostanie "Connection reset by peer" zamiast czystej
odpowiedzi protokolu. Obejscie w prawdziwym uzyciu: imapsync --nosslcheck.
"""
import socket

LICZBA_POLACZEN = 4  # 2 hosty x (sonda SSL + polaczenie wlasciwe)

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 9301))
s.listen(LICZBA_POLACZEN)
for _ in range(LICZBA_POLACZEN):
    conn, addr = s.accept()
    conn.sendall(b"* OK Nexus-Test fikcyjny serwer IMAP gotowy\r\n")
    try:
        conn.recv(4096)
    except Exception:
        pass
    conn.sendall(b"* BAD Nexus fikcyjny serwer zawsze odrzuca\r\n")
    conn.close()
