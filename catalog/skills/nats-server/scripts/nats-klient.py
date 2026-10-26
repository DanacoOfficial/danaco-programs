#!/usr/bin/env python3
# skill: nats-server
# danaco-id: danaco-id-0311
# program: nats-server
# plik: scripts/nats-klient.py
"""Minimalny klient NATS na surowym protokole tekstowym (na serwerze nie ma CLI nats ani nats-py).

Użycie:
  nats-klient.py PORT pubsub TEMAT TREŚĆ        subskrypcja i publikacja w jednym połączeniu
  nats-klient.py PORT kolejka                   JetStream: strumień workqueue, konsument z ack, ponowienie
  nats-klient.py PORT kv KOSZYK KLUCZ WARTOŚĆ    JetStream KV: zapis i odczyt wartości
Opcjonalnie zmienne NATS_USER i NATS_PASS do uwierzytelnienia.
"""
import json
import os
import socket
import sys
import time
import uuid


class Polaczenie:
    def __init__(self, port):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=5)
        self.f = self.s.makefile("rb")
        self.f.readline()
        opcje = {"verbose": False, "headers": True, "no_responders": True}
        if os.environ.get("NATS_USER"):
            opcje.update(user=os.environ["NATS_USER"], **{"pass": os.environ.get("NATS_PASS", "")})
        self.wyslij(f"CONNECT {json.dumps(opcje)}\r\nPING\r\n".encode())
        odp = self.f.readline().decode().strip()
        if odp != "PONG":
            sys.exit(f"odmowa serwera: {odp}")
        self.skrzynka = "_INBOX." + uuid.uuid4().hex
        self.wyslij(f"SUB {self.skrzynka}.* 1\r\n".encode())

    def wyslij(self, dane):
        self.s.sendall(dane)

    def publikuj(self, temat, tresc, odpowiedz=None):
        b = tresc.encode()
        r = f" {odpowiedz}" if odpowiedz else ""
        self.wyslij(f"PUB {temat}{r} {len(b)}\r\n".encode() + b + b"\r\n")

    def czytaj(self):
        while True:
            linia = self.f.readline().decode().strip()
            if linia == "PING":
                self.wyslij(b"PONG\r\n")
                continue
            if linia.startswith(("MSG", "HMSG")):
                cz = linia.split()
                naglowki = cz[0] == "HMSG"
                dlugosc = int(cz[-1])
                dane = self.f.read(dlugosc)
                self.f.read(2)
                odpowiedz = cz[3] if len(cz) == (6 if naglowki else 5) else None
                if naglowki:
                    dane = dane[int(cz[-2]):]
                return cz[1], odpowiedz, dane.decode()

    def zadaj(self, temat, tresc=""):
        self.publikuj(temat, tresc, f"{self.skrzynka}.{uuid.uuid4().hex[:8]}")
        return json.loads(self.czytaj()[2] or "{}")


def pubsub(p, temat, tresc):
    p.wyslij(f"SUB {temat} 2\r\n".encode())
    p.publikuj(temat, tresc)
    temat_odebrany, _, dane = p.czytaj()
    print(f"odebrano na {temat_odebrany}: {dane}")


def kolejka(p):
    cfg = {"name": "ZADANIA", "subjects": ["zadania.>"], "retention": "workqueue", "storage": "file"}
    print("strumien:", p.zadaj("$JS.API.STREAM.CREATE.ZADANIA", json.dumps(cfg))["config"]["retention"])
    for i in range(3):
        p.zadaj("zadania.faktury", json.dumps({"nr": i}))
    kons = {"stream_name": "ZADANIA", "config": {"durable_name": "pracownik", "ack_policy": "explicit",
                                                 "ack_wait": 2 * 10**9, "max_deliver": 3}}
    p.zadaj("$JS.API.CONSUMER.CREATE.ZADANIA.pracownik", json.dumps(kons))

    def pobierz():
        p.publikuj("$JS.API.CONSUMER.MSG.NEXT.ZADANIA.pracownik", "", f"{p.skrzynka}.n{uuid.uuid4().hex[:6]}")
        return p.czytaj()

    _, ack, dane = pobierz()
    p.publikuj(ack, "")
    print("potwierdzone:", dane)
    _, ack, dane = pobierz()
    print("bez potwierdzenia:", dane)
    time.sleep(2.5)
    _, ack, dane = pobierz()
    print("ponowione po ack_wait:", dane, "dostarczenie nr", ack.split(".")[5])
    p.publikuj(ack, "")
    _, ack, dane = pobierz()
    p.publikuj(ack, "")
    time.sleep(0.3)
    print("w strumieniu zostalo:", p.zadaj("$JS.API.STREAM.INFO.ZADANIA")["state"]["messages"])


def kv(p, koszyk, klucz, wartosc):
    cfg = {"name": f"KV_{koszyk}", "subjects": [f"$KV.{koszyk}.>"], "max_msgs_per_subject": 1,
           "allow_rollup_hdrs": True, "deny_delete": True, "allow_direct": True, "storage": "file"}
    p.zadaj(f"$JS.API.STREAM.CREATE.KV_{koszyk}", json.dumps(cfg))
    print("zapis seq:", p.zadaj(f"$KV.{koszyk}.{klucz}", wartosc)["seq"])
    p.publikuj(f"$JS.API.DIRECT.GET.KV_{koszyk}.$KV.{koszyk}.{klucz}", "", f"{p.skrzynka}.kv")
    print(f"{klucz} =", p.czytaj()[2])


def main():
    port, tryb, *reszta = sys.argv[1:]
    p = Polaczenie(int(port))
    {"pubsub": pubsub, "kolejka": kolejka, "kv": kv}[tryb](p, *reszta)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nats-server` · danaco-id-0311 · plik `scripts/nats-klient.py`
