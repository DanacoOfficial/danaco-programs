"""Testy agentów w tle (F2.1): serwer MCP `danaco-agents`, stan i widoki w `agenci_w_tle.py`, polecenia i zakazy w hooku trybów pracy.

Uruchomienie: python3 tests/test_agents.py. Stan agentów leży w katalogu tymczasowym (podmiana `baza`), proces w tle i Code CLI nie są
uruchamiane (prawdziwą drogę sprawdza dowód na żywym systemie: osobny proces, konto modelu, wynik, wznowienie).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KORZEN = Path(__file__).resolve().parents[2]
MCP = KORZEN / "danaco-mcp-programs-config"
SKRYPTY = KORZEN / "danaco-serwer-config" / "hooks" / "work-mode" / "scripts"
sys.dont_write_bytecode = True
sys.path[:0] = [str(MCP), str(SKRYPTY)]

import agenci_w_tle as A  # noqa: E402
import commands as P  # noqa: E402
import event_handler as H  # noqa: E402
import rules as R  # noqa: E402
import state as S  # noqa: E402


class SerwerMcpTests(unittest.TestCase):
    def test_lista_narzedzi_bez_zmiennych_srodowiska(self) -> None:
        wejscie = "\n".join(json.dumps(m) for m in (
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})) + "\n"
        wynik = subprocess.run([sys.executable, str(MCP / "danaco-agents.py")], input=wejscie, capture_output=True, text=True,
                               env={"PATH": os.environ["PATH"]}, check=True)
        odpowiedzi = {json.loads(w)["id"]: json.loads(w) for w in wynik.stdout.splitlines()}
        nazwy = {t["name"] for t in odpowiedzi[2]["result"]["tools"]}
        self.assertEqual(nazwy, {"agent_uruchom", "agent_wynik", "agent_wiadomosc", "agent_zatrzymaj"})
        self.assertEqual(odpowiedzi[1]["result"]["serverInfo"]["name"], "danaco-agents")

    def test_rejestr_serwerow_i_miejsca_podagentow(self) -> None:
        rejestr = (MCP / "servers.tsv").read_text(encoding="utf-8")
        self.assertIn("danaco-agents\tdanaco-agents.py", rejestr)
        konfig = A.konfiguracja()
        for typ, wzorzec in konfig["miejsca"].items():
            for konto in konfig["konta"]:
                miejsce = wzorzec.format(konto=konfig.get("przyrostki_miejsc", {}).get(konto, konto))
                katalog = KORZEN / "danaco-code-cli-config" / "danaco-official-config" / miejsce.split("/", 1)[1]
                self.assertTrue((katalog / "miejsce.json").is_file(), miejsce)
                narzedzia = json.loads((katalog / "narzedzia.json").read_text(encoding="utf-8"))
                self.assertNotIn("Agent", narzedzia["wbudowane"], miejsce)
                self.assertEqual(narzedzia["mcp"], [], miejsce)
                self.assertEqual(json.loads((katalog / "miejsce.json").read_text(encoding="utf-8"))["konto"], konto)


class StanAgentowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.stara_baza, self.stare_konto = A.baza, A.konto_systemowe
        A.baza = lambda konto=None: self.tmp.name
        A.konto_systemowe = lambda: "admin"

    def tearDown(self) -> None:
        A.baza, A.konto_systemowe = self.stara_baza, self.stare_konto
        self.tmp.cleanup()

    def agent(self, sesja: str, nr: int, **pola) -> str:
        katalog = A.katalog_agenta(sesja, nr)
        os.makedirs(os.path.join(katalog, "skrzynka"), exist_ok=True)
        dane = {"nr": nr, "id": f"id-{nr}", "sesja": sesja, "typ": "rozpoznanie", "miejsce": "danaco-official/podagent-rozpoznanie-admin",
                "model": "claude-sonnet-5-5", "opis": "opis zadania", "zadanie": "zadanie", "stan": "pracuje", "start": A.teraz(),
                "koniec": None, "konto_systemowe": "admin", "uid": os.getuid(), "konto_modelu": "konto-2", "konto_modelu_sesji": "konto-3",
                "ostatni_krok": "narzędzie Read: plik", "wynik": "", "blad": "", "tur": 0, "pid_runnera": os.getpid(), "pid_procesu": None}
        dane.update(pola)
        A.zapisz_json(os.path.join(katalog, "agent.json"), dane)
        return katalog

    def test_normalizacja_sesji_jak_w_hooku(self) -> None:
        for sesja in ("653e670e-aaaa-bbbb", "a/b c:d", "..ukryta", "x" * 200, ""):
            self.assertEqual(A.bezpieczna_sesja(sesja), S.bezpieczna_sesja(sesja))

    def test_lista_i_podglad(self) -> None:
        katalog = self.agent("s1", 1)
        with open(os.path.join(katalog, "przebieg.jsonl"), "w", encoding="utf-8") as plik:
            plik.write(json.dumps({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Read", "input": {"file_path": "/x/README.md"}}]}}) + "\n")
            plik.write(json.dumps({"type": "user", "message": {"content": [
                {"type": "tool_result", "content": "treść pliku"}]}}) + "\n")
        lista = A.lista_tekst("s1")
        self.assertIn("#1", lista)
        self.assertIn("konto-2", lista)
        podglad = A.podglad_tekst("s1", 1)
        self.assertIn("narzędzie Read: /x/README.md", podglad)
        self.assertIn("wynik narzędzia: treść pliku", podglad)
        self.assertIn("brak", A.lista_tekst("inna"))

    def test_proces_ktory_zginal_to_blad(self) -> None:
        self.agent("s2", 1, pid_runnera=2 ** 22 + 7)
        self.assertEqual(A.wczytaj("s2", 1)["stan"], "blad")

    def test_powiadomienie_raz(self) -> None:
        self.agent("s3", 1, stan="gotowy", koniec=A.teraz(), wynik="gotowy wynik")
        self.assertIn("gotowy wynik", A.powiadomienia("s3"))
        self.assertEqual(A.powiadomienia("s3"), "")

    def test_powiadomienie_to_jeden_wiersz_z_pierwszym_zdaniem(self) -> None:
        dlugi = "Zrobione: zmieniono trzy pliki. " + "Szczegóły drugiego zdania. " * 400 + "\n" + "kolejny wiersz\n" * 100
        self.agent("s3a", 2, stan="gotowy", koniec=A.teraz(), wynik=dlugi)
        tekst = A.powiadomienia("s3a")
        self.assertEqual(tekst, "Podagent #2 (rozpoznanie) zakończył: Zrobione: zmieniono trzy pliki.; wynik: agent_wynik nr 2")
        self.assertEqual(len(tekst.splitlines()), 1)

    def test_powiadomienie_pierwsze_zdanie_najwyzej_160_znakow(self) -> None:
        self.agent("s3b", 1, stan="gotowy", koniec=A.teraz(), wynik="# " + "a" * 500)
        tresc = A.powiadomienia("s3b").split(": ", 1)[1].rsplit("; wynik:", 1)[0]
        self.assertLessEqual(len(tresc), 160)
        self.assertTrue(tresc.endswith("…"))

    def test_powiadomienie_blad_oznaczony_stanem(self) -> None:
        self.agent("s3c", 1, stan="blad", koniec=A.teraz(), blad="proces padł. Szczegóły dalej.")
        self.assertEqual(A.powiadomienia("s3c"),
                         "Podagent #1 (rozpoznanie) zakończył (błąd): proces padł.; wynik: agent_wynik nr 1")

    def test_wynik_skrocony_i_plik_z_pelnym_wynikiem(self) -> None:
        pelny = "\n".join(f"wiersz {i}" for i in range(300))
        self.agent("s3d", 1, stan="gotowy", koniec=A.teraz(), wynik=pelny)
        skrocony = A.opis_agenta(A.wczytaj("s3d", 1))
        self.assertIn("wiersz 39", skrocony)
        self.assertNotIn("wiersz 40\n", skrocony)
        self.assertIn("skrócony do 40 wierszy / 4000 znaków", skrocony)
        sciezka = os.path.join(A.katalog_agenta("s3d", 1), "wynik.txt")
        self.assertIn(sciezka, skrocony)
        with open(sciezka, encoding="utf-8") as plik:
            self.assertEqual(plik.read(), pelny)
        self.assertEqual(oct(os.stat(sciezka).st_mode & 0o777), "0o600")
        calosc = A.opis_agenta(A.wczytaj("s3d", 1), True, True)
        self.assertIn("wiersz 299", calosc)
        self.assertNotIn("skrócony", calosc)

    def test_wynik_skrocony_do_4000_znakow(self) -> None:
        self.agent("s3e", 1, stan="gotowy", koniec=A.teraz(), wynik="x" * 9000)
        skrocony = A.opis_agenta(A.wczytaj("s3e", 1))
        self.assertLessEqual(max(len(w) for w in skrocony.splitlines()), 4000)

    def test_krotki_wynik_bez_dopisku_o_skroceniu(self) -> None:
        self.agent("s3f", 1, stan="gotowy", koniec=A.teraz(), wynik="krótko")
        opis = A.opis_agenta(A.wczytaj("s3f", 1))
        self.assertIn("krótko", opis)
        self.assertNotIn("skrócony", opis)

    def test_wiadomosc_do_zywego_i_wznowienie_zakonczonego(self) -> None:
        zywy = self.agent("s4", 1)
        dane = A.wiadomosc("s4", 1, "zrób jeszcze to")
        self.assertFalse(dane["_wznowiony"])
        self.assertTrue(A.czeka_wiadomosc("s4", 1))
        self.assertTrue(any(n.endswith(".json") for n in os.listdir(os.path.join(zywy, "skrzynka"))))
        uruchomione = []
        stary = A.uruchom_runner
        A.uruchom_runner = lambda katalog: uruchomione.append(katalog) or os.getpid()
        try:
            self.agent("s4", 2, stan="gotowy", koniec=A.teraz(), pid_runnera=2 ** 22 + 9, sesja_zalozona=True, sesja_cli="id-2")
            dane = A.wiadomosc("s4", 2, "wznów")
        finally:
            A.uruchom_runner = stary
        self.assertTrue(dane["_wznowiony"])
        self.assertEqual(uruchomione, [A.katalog_agenta("s4", 2)])
        with self.assertRaises(A.BladAgenta):
            A.wiadomosc("s4", 1, "   ")
        with self.assertRaises(A.BladAgenta):
            A.wiadomosc("s4", 99, "nie ma takiego")

    def test_limit_jednoczesnych_i_walidacja(self) -> None:
        # Limit pochodzi z agenci.json (decyzja Danaco Official: 1000); test podstawia mały limit, żeby nie zakładać 1000 agentów.
        self.assertEqual(A.konfiguracja()["limit_jednoczesnych"], 1000)
        limit = 3
        for nr in range(1, limit + 1):
            self.agent("s5", nr)
        stare = (A.blokady_dla_podagenta, A.czekaj_na_konto, A.konfiguracja)
        konfig_pelna = A.konfiguracja()
        A.blokady_dla_podagenta = lambda sesja: ("sleep", "test")
        A.czekaj_na_konto = lambda sesja, nr, limit: A.wczytaj(sesja, nr)
        A.konfiguracja = lambda: {**konfig_pelna, "limit_jednoczesnych": limit}
        try:
            with self.assertRaisesRegex(A.BladAgenta, f"Limit {limit}"):
                A.uruchom("s5", "ogolny", "zadanie")
            with self.assertRaisesRegex(A.BladAgenta, "Nieznany typ"):
                A.uruchom("s6", "nieznany", "zadanie")
            with self.assertRaisesRegex(A.BladAgenta, "niedozwolony"):
                A.uruchom("s6", "ogolny", "zadanie", model="gpt-x")
            with self.assertRaisesRegex(A.BladAgenta, "wyłącznie na modelu claude-opus-5-5"):
                A.uruchom("s6", "weryfikator", "zadanie", model="claude-sonnet-5-5")
            with self.assertRaisesRegex(A.BladAgenta, "puste"):
                A.uruchom("s6", "ogolny", "  ")
        finally:
            A.blokady_dla_podagenta, A.czekaj_na_konto, A.konfiguracja = stare

    def test_widok_polecenia_agentow_w_hooku(self) -> None:
        self.agent("s7", 1, stan="gotowy", koniec=A.teraz(), wynik="odpowiedź podagenta")
        self.assertIn("#1", H.widok_agentow_tla("s7", "lista", ""))
        self.assertIn("Użycie", H.widok_agentow_tla("s7", "podglad", ""))
        self.assertIn("Użycie", H.widok_agentow_tla("s7", "napisz", "1"))
        self.assertIn("nie istnieje", H.widok_agentow_tla("s7", "podglad", "5"))
        stare = H.OCZEKIWANIE_NA_PODAGENTA_S
        H.OCZEKIWANIE_NA_PODAGENTA_S = 0
        try:
            tekst = H.widok_agentow_tla("s7", "napisz", "1 dopisz coś")
        finally:
            H.OCZEKIWANIE_NA_PODAGENTA_S = stare
        self.assertIn("przekazana", tekst)
        self.assertTrue(A.czeka_wiadomosc("s7", 1))


class PoleceniaIZakazyTests(unittest.TestCase):
    def test_polecenia_agentow_w_tle(self) -> None:
        pary, reszta = P.rozpoznaj("/agent-napisz 2 popraw plik")
        self.assertEqual(pary, [("agent-napisz", "2 popraw plik")])
        self.assertEqual(P.POLECENIA["agent-lista"][0], "agenci-tlo")
        self.assertEqual(P.POLECENIA["agent-podglad"], ("agenci-tlo", "podglad"))
        self.assertNotIn("agent-agent-lista", P.POLECENIA)
        self.assertEqual(P.rozpoznaj("/agent-lista")[0], [("agent-lista", "")])
        self.assertEqual(P.POLECENIA["agent-web-off"][0], "agent-blok")  # tryby agentów bez zmian

    def test_zakaz_kolejnych_agentow(self) -> None:
        for narzedzie in ("Agent", "mcp__danaco-agents__agent_uruchom", "mcp__danaco-agents__agent_wiadomosc"):
            self.assertTrue(R.blokada_drugiego_poziomu(narzedzie, {}, None), narzedzie)
            self.assertTrue(R.blokada_podagentow_narzedzie(narzedzie), narzedzie)
        for polecenie in ("claude -p 'zrób'", "/danaco-server/danaco-services/code-cli/bin/danaco-official-engine-production --resume x",
                          "danaco-code-cli uruchom danaco-official/podagent-ogolny-admin"):
            self.assertTrue(R.blokada_drugiego_poziomu("Bash", {"command": polecenie}, polecenie), polecenie)
        self.assertIsNone(R.blokada_podagentow_narzedzie("mcp__danaco-agents__agent_wynik"))

    def test_podagent_rozpoznany_po_zmiennej(self) -> None:
        stara = os.environ.pop("DANACO_PODAGENT", None)
        try:
            self.assertFalse(H.czy_podagent())
            os.environ["DANACO_PODAGENT"] = "1"
            self.assertTrue(H.czy_podagent())
            self.assertEqual(H.powiadomienia_agentow("dowolna"), "")
        finally:
            os.environ.pop("DANACO_PODAGENT", None)
            if stara is not None:
                os.environ["DANACO_PODAGENT"] = stara


if __name__ == "__main__":
    unittest.main()
