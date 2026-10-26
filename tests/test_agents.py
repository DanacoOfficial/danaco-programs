"""Testy agentów w tle (F2.1): serwer MCP `danaco-agents`, stan i widoki w `background_agents.py`, polecenia i zakazy w hooku trybów pracy.

Uruchomienie: python3 tests/test_agents.py. Stan agentów leży w katalogu tymczasowym (podmiana `baza`), proces w tle i Code CLI nie są
uruchamiane (prawdziwą drogę sprawdza dowód na żywym systemie: osobny proces, konto modelu, wynik, wznowienie).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
POWOD_WYCOFANIA = "profile pomocnicze danaco-official usunięte 17.10.2026 (decyzja Danaco Official: jedna konfiguracja na użytkownika); funkcja do przebudowy"
from pathlib import Path

KORZEN = Path(__file__).resolve().parents[2]
MCP = KORZEN / "danaco-mcp-programs-config"
SKRYPTY = KORZEN / "danaco-server-config" / "hooks" / "work-mode" / "scripts"
sys.dont_write_bytecode = True
sys.path[:0] = [str(MCP), str(SKRYPTY)]

import agent_display as D  # noqa: E402
import agent_registry as RG  # noqa: E402
import background_agents as A  # noqa: E402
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
        self.assertEqual(nazwy, {"agent_run", "agent_result", "agent_message", "agent_stop"})
        polskie = {"typ", "zadanie", "opis", "katalog", "nr", "czekaj_s", "pelny", "tekst", "badacz", "wykonawca", "kontroler", "debuger"}
        for narzedzie in odpowiedzi[2]["result"]["tools"]:
            wlasciwosci = narzedzie["inputSchema"]["properties"]
            self.assertEqual(set(wlasciwosci) & polskie, set(), narzedzie["name"])
            self.assertEqual(set(wlasciwosci.get("role", {}).get("enum", [])) & polskie, set())
        self.assertEqual(odpowiedzi[1]["result"]["serverInfo"]["name"], "danaco-agents")

    @unittest.skip(POWOD_WYCOFANIA)
    def test_rejestr_serwerow_i_miejsca_podagentow(self) -> None:
        rejestr = (MCP / "servers.tsv").read_text(encoding="utf-8")
        self.assertIn("danaco-agents\tdanaco-agents.py", rejestr)
        konfig = A.konfiguracja()
        for typ, wzorzec in konfig["miejsca"].items():
            for konto in konfig["konta"]:
                miejsce = wzorzec.format(konto=konfig.get("przyrostki_miejsc", {}).get(konto, konto))
                katalog = KORZEN / "danaco-users-config" / konto / miejsce.split("/", 1)[1]
                self.assertTrue((katalog / "account.json").is_file(), miejsce)
                narzedzia = json.loads((katalog / "tools.json").read_text(encoding="utf-8"))
                self.assertNotIn("Agent", narzedzia["builtin"], miejsce)
                # Podagent ma serwer programów, ale nie ma żadnego narzędzia agentów (agent nie uruchamia agentów).
                self.assertEqual([n for n in narzedzia["mcp"] if n.startswith("mcp__danaco-agents__")], [], miejsce)
                self.assertEqual(json.loads((katalog / "account.json").read_text(encoding="utf-8"))["account"], konto)


class StanAgentowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.pomiar = tempfile.TemporaryDirectory()
        self.rejestr = os.path.join(self.pomiar.name, "rejestr")
        self.stara_baza, self.stare_konto = A.baza, A.konto_systemowe
        self.stare_widoku = (RG.registry_dir, A.plik_stanu_kont, A.pliki_konfiguracji_kont)
        self.stare_srodowisko = {k: os.environ.pop(k) for k in ("DANACO_SUBAGENT", "CLAUDE_CODE_SESSION_ID") if k in os.environ}
        A.baza = lambda konto=None: self.tmp.name
        A.konto_systemowe = lambda: "admin"
        RG.registry_dir = lambda: self.rejestr
        A.plik_stanu_kont = lambda: os.path.join(self.pomiar.name, "state.json")
        A.pliki_konfiguracji_kont = lambda: [os.path.join(self.pomiar.name, "config.json")]

    def tearDown(self) -> None:
        A.baza, A.konto_systemowe = self.stara_baza, self.stare_konto
        RG.registry_dir, A.plik_stanu_kont, A.pliki_konfiguracji_kont = self.stare_widoku
        os.environ.update(self.stare_srodowisko)
        self.tmp.cleanup()
        self.pomiar.cleanup()

    def pomiar_kont(self, wpisy: dict, wiek_s: float = 0, etykiety: dict | None = None, max_wiek_s: int = 900) -> None:
        """Mock state.json (ułamki wykorzystania) i config.json (etykiety) kont modelu."""
        czas = int(time.time() - wiek_s)
        stan = {"updated_at": czas, "accounts": {k: dict(v, checked_at=czas) for k, v in wpisy.items()}}
        with open(os.path.join(self.pomiar.name, "state.json"), "w", encoding="utf-8") as plik:
            json.dump(stan, plik)
        with open(os.path.join(self.pomiar.name, "config.json"), "w", encoding="utf-8") as plik:
            json.dump({"labels": etykiety or {}, "max_state_age_s": max_wiek_s}, plik)

    def agent_konta(self, konto: str, sesja: str, nr: int, **pola) -> None:
        """Wpis agenta innego konta w rejestrze wszystkich sesji (dla licznika M)."""
        dane = {"nr": nr, "id": f"{konto}-{nr}", "sesja": sesja, "typ": "ogolny", "model": "m", "opis": "cel", "stan": "pracuje",
                "start": A.teraz(), "koniec": None, "konto_systemowe": konto, "pid_runnera": os.getpid(), **pola}
        RG.ensure_dir()
        RG.write_json_atomic(RG.entry_path(A.registry_key(dane)), RG.entry_from_agent(A.registry_key(dane), dane))

    def agent(self, sesja: str, nr: int, **pola) -> str:
        katalog = A.katalog_agenta(sesja, nr)
        os.makedirs(os.path.join(katalog, "skrzynka"), exist_ok=True)
        dane = {"nr": nr, "id": f"id-{nr}", "sesja": sesja, "typ": "rozpoznanie", "miejsce": "danaco-official/subagent-research-agent",
                "model": "claude-sonnet-5-5", "opis": "opis zadania", "zadanie": "zadanie", "stan": "pracuje", "start": A.teraz(),
                "koniec": None, "konto_systemowe": "admin", "uid": os.getuid(), "konto_modelu": "account-2", "konto_modelu_sesji": "account-3",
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
        self.assertIn("account-2", lista)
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
        self.assertEqual(tekst, "Podagent #2 — opis zadania — zakończył: Zrobione: zmieniono trzy pliki.; wynik: agent_result nr 2")
        self.assertEqual(len(tekst.splitlines()), 1)

    def test_powiadomienie_pierwsze_zdanie_najwyzej_160_znakow(self) -> None:
        self.agent("s3b", 1, stan="gotowy", koniec=A.teraz(), wynik="# " + "a" * 500)
        tresc = A.powiadomienia("s3b").split(": ", 1)[1].rsplit("; wynik:", 1)[0]
        self.assertLessEqual(len(tresc), 160)
        self.assertTrue(tresc.endswith("…"))

    def test_powiadomienie_blad_oznaczony_stanem(self) -> None:
        self.agent("s3c", 1, stan="blad", koniec=A.teraz(), blad="proces padł. Szczegóły dalej.")
        self.assertEqual(A.powiadomienia("s3c"),
                         "Podagent #1 — opis zadania — zakończył (błąd): proces padł.; wynik: agent_result nr 1")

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

    def test_powiadomienie_cel_obciety_do_80_znakow(self) -> None:
        self.agent("s3g", 1, stan="gotowy", koniec=A.teraz(), wynik="Gotowe.", opis="c" * 200)
        tekst = A.powiadomienia("s3g")
        cel = tekst.split(" — ")[1]
        self.assertEqual(len(cel), 80)
        self.assertTrue(cel.endswith("…"))
        self.assertEqual(len(tekst.splitlines()), 1)

    def test_cel_to_pierwszy_wiersz_komunikatu(self) -> None:
        self.agent("s8", 1, opis="Naprawa widoku listy", zadanie="Pełna treść zadania\ndruga linia")
        uruchom = A.opis_agenta(A.wczytaj("s8", 1), False, z_zadaniem=True).splitlines()
        self.assertEqual(uruchom[0], "cel: Naprawa widoku listy")
        self.assertEqual(uruchom[1:3], ["zadanie: Pełna treść zadania", "  druga linia"])
        for narzedzie in (A.opis_agenta(A.wczytaj("s8", 1)), A.opis_agenta(A.wczytaj("s8", 1), False, wiadomosc="dopisek")):
            self.assertTrue(narzedzie.startswith("cel: Naprawa widoku listy\n"))
        wiersze = uruchom[3:]
        self.assertTrue(wiersze[0].startswith("podagent: #1 (w tej sesji pracuje: 1, na serwerze łącznie: "), wiersze[0])
        self.assertTrue(wiersze[0].endswith(" | typ: rozpoznanie | stan: pracuje"))
        self.assertTrue(wiersze[1].startswith("konto: account-2 ("), wiersze[1])
        self.assertTrue(wiersze[1].endswith(" | model: claude-sonnet-5-5 | konto systemowe: admin"), wiersze[1])
        self.assertRegex(wiersze[2], r"^proces: w tle \d+, Code CLI - \| czas: \d+:\d\d \| tur: 0$")
        self.assertEqual(wiersze[3], "ostatni krok: narzędzie Read: plik")

    def test_zadanie_bedace_sciezka_pokazuje_sciezke(self) -> None:
        for nr, zadanie in enumerate(("/danaco-server/work/zadanie-12.md", "Przeczytaj i wykonaj zadanie z pliku /danaco-server/work/zadanie-12.md."), 1):
            self.agent("s9", nr, zadanie=zadanie, opis="Zadanie z pliku")
            self.assertIn("\nzadanie: /danaco-server/work/zadanie-12.md\n", A.opis_agenta(A.wczytaj("s9", nr), False, z_zadaniem=True))
        self.agent("s9", 3, zadanie="Zmień plik /etc/hosts i sprawdź usługę", opis="Zmiana")
        self.assertIn("\nzadanie: Zmień plik /etc/hosts i sprawdź usługę\n", A.opis_agenta(A.wczytaj("s9", 3), False, z_zadaniem=True))
        self.assertIsNone(D.file_reference("dwa wiersze\n/danaco-server/x/y.md"))

    def test_konto_jako_domena_z_etykiet_i_nazwa_bez_etykiety(self) -> None:
        wpisy = {"account-2": {"util_5h": 0.12, "util_7d": 0.634}, "account-3": {"util_5h": 1.0, "util_7d": 0.0}}
        self.pomiar_kont(wpisy, etykiety={"account-2": "danaco.pl", "account-3": ""})
        self.agent("s10", 1, konto_modelu="account-2")
        self.agent("s10", 2, konto_modelu="account-3")
        self.assertIn("\nkonto: @danaco.pl (5 h: pozostało 88 %, tydzień: pozostało 37 %) | model:", A.opis_agenta(A.wczytaj("s10", 1)))
        self.assertIn("\nkonto: account-3 (5 h: pozostało 0 %, tydzień: pozostało 100 %) | model:", A.opis_agenta(A.wczytaj("s10", 2)))
        self.assertEqual(D.account_label("account-9", {"labels": {}}), "account-9")
        self.assertEqual(D.account_label("account-9", {"labels": {"account-9": "@x.pl"}}), "@x.pl")

    def test_etykiety_z_pliku_labels_json_obok_konfiguracji(self) -> None:
        with tempfile.TemporaryDirectory() as katalog:
            with open(os.path.join(katalog, "config.json"), "w", encoding="utf-8") as plik:
                json.dump({"labels": {"account-2": "", "account-3": "@stare.pl"}, "max_state_age_s": 900}, plik)
            with open(os.path.join(katalog, "labels.json"), "w", encoding="utf-8") as plik:
                json.dump({"account-2": "@nowa.pl", "account-3": "", "account-4": "@d.pl"}, plik)
            konfig = D.load_accounts_config([os.path.join(katalog, "config.json")])
        self.assertEqual(D.account_label("account-2", konfig), "@nowa.pl")
        self.assertEqual(D.account_label("account-3", konfig), "@stare.pl")
        self.assertEqual(D.account_label("account-4", konfig), "@d.pl")
        self.assertEqual(D.account_label("account-5", konfig), "account-5")

    def test_limit_brak_pomiaru_i_pomiar_sprzed_minut(self) -> None:
        self.agent("s11", 1, konto_modelu="account-2")
        self.assertIn("konto: account-2 (limit: brak pomiaru)", A.opis_agenta(A.wczytaj("s11", 1)))
        self.pomiar_kont({"account-2": {"util_5h": 0.5, "util_7d": 0.25}}, wiek_s=1230)
        self.assertIn("konto: account-2 (5 h: pozostało 50 %, tydzień: pozostało 75 %, pomiar sprzed 20 min)", A.opis_agenta(A.wczytaj("s11", 1)))
        self.pomiar_kont({"account-2": {"util_5h": 0.5, "util_7d": 0.25}}, wiek_s=100)
        self.assertNotIn("pomiar sprzed", A.opis_agenta(A.wczytaj("s11", 1)))
        self.agent("s11", 2, konto_modelu=None)
        self.assertIn("konto: wybór konta w toku", A.opis_agenta(A.wczytaj("s11", 2)))

    def test_session_and_server_counters_from_registry(self) -> None:
        for nr in (1, 2):
            self.agent("s12", nr)
            RG.sync(A.registry_key(A.wczytaj("s12", nr)), A.wczytaj("s12", nr))
        self.agent("s12", 3, stan="gotowy", koniec=A.teraz())
        RG.sync(A.registry_key(A.wczytaj("s12", 3)), A.wczytaj("s12", 3))
        self.agent_konta("danaco-agent", "inna", 1)
        self.agent_konta("danaco-agent", "inna", 2, stan="gotowy")
        self.agent_konta("danaco-hub", "martwy", 1, pid_runnera=2 ** 22 + 5)
        opis = A.opis_agenta(A.wczytaj("s12", 1))
        self.assertIn("podagent: #1 (w tej sesji pracuje: 2, na serwerze łącznie: 3) | typ:", opis)
        self.assertNotIn("sesje niedostępne", opis)
        self.assertEqual(RG.running_count(), 3)

    def test_wiadomosc_w_odpowiedzi_i_sciezka_pliku(self) -> None:
        katalog = self.agent("s13", 1, zadanie="zadanie")
        A.dopisz_wiadomosc(katalog, "agent główny", "zadanie")
        A.dopisz_wiadomosc(katalog, "Danaco Official", "Dopisz test układu.")
        A.dopisz_wiadomosc(katalog, "agent główny", "/danaco-server/work/poprawka.md")
        dane = A.wczytaj("s13", 1)
        wiadomosci = A.wiadomosci_agenta(dane, 3)
        self.assertEqual([w["tekst"] for w in wiadomosci], ["Dopisz test układu.", "/danaco-server/work/poprawka.md"])
        odpowiedz = A.opis_agenta(dane, False, wiadomosc="Zrób jeszcze to.")
        self.assertRegex(odpowiedz.splitlines()[1], r"^wiadomość \(od agent główny, \d\d:\d\d UTC\): Zrób jeszcze to\.$")
        self.assertNotIn("\nzadanie:", odpowiedz)
        podglad = A.podglad_tekst("s13", 1)
        self.assertRegex(podglad, r"wiadomość \(od Danaco Official, [\d:]+ UTC\): Dopisz test układu\.")
        self.assertRegex(podglad, r"wiadomość \(od agent główny, [\d:]+ UTC\): /danaco-server/work/poprawka\.md")
        self.assertTrue(podglad.startswith("cel: opis zadania\nzadanie: zadanie\n"))

    def test_lista_to_bloki_trzech_wierszy_z_licznikami(self) -> None:
        self.pomiar_kont({"account-2": {"util_5h": 0.2, "util_7d": 0.4}}, etykiety={"account-2": "danaco.pl"})
        self.agent("s14", 1, opis="Pierwszy cel", zadanie="Pierwszy cel")
        self.agent("s14", 2, stan="gotowy", koniec=A.teraz(), opis="Drugi cel", zadanie="x" * 300, ostatni_krok="koniec")
        self.agent("s14", 3, opis="Trzeci cel", zadanie="/danaco-server/work/trzeci.md")
        naglowek, *bloki = A.lista_tekst("s14").split("\n\n")
        self.assertEqual(naglowek, "Podagenci tej sesji: 3 (w tej sesji pracuje: 2, na serwerze łącznie: 0)")
        self.assertEqual(len(bloki), 4)
        for blok in bloki[:3]:
            self.assertEqual(len(blok.splitlines()), 3, blok)
        pierwszy, drugi, trzeci = (b.splitlines() for b in bloki[:3])
        self.assertEqual(pierwszy[0], "cel: Pierwszy cel")
        self.assertEqual(drugi[0], "cel: Drugi cel | zadanie: " + "x" * 99 + "…")
        self.assertEqual(trzeci[0], "cel: Trzeci cel | zadanie: /danaco-server/work/trzeci.md")
        self.assertRegex(pierwszy[1], r"^podagent: #1 \| typ: rozpoznanie \| stan: pracuje \| konto: @danaco\.pl "
                                       r"\(5 h: pozostało 80 %, tydzień: pozostało 60 %\) \| czas: \d+:\d\d$")
        self.assertEqual(drugi[2], "ostatni krok: koniec")
        self.assertTrue(bloki[3].startswith("Przebieg:"))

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

    @unittest.skip(POWOD_WYCOFANIA)
    def test_limit_jednoczesnych_i_walidacja(self) -> None:
        # Limit pochodzi z agents.json (decyzja Danaco Official: 1000); test podstawia mały limit, żeby nie zakładać 1000 agentów.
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
        self.assertIn("Składnia polecenia: /zespol-agenci-podglad", H.widok_agentow_tla("s7", "podglad", ""))
        self.assertIn("Składnia polecenia: /zespol-agenci-napisz", H.widok_agentow_tla("s7", "napisz", "1"))
        self.assertIn("nie istnieje", H.widok_agentow_tla("s7", "podglad", "5"))
        stare = H.OCZEKIWANIE_NA_PODAGENTA_S
        H.OCZEKIWANIE_NA_PODAGENTA_S = 0
        try:
            tekst = H.widok_agentow_tla("s7", "napisz", "1 dopisz coś")
        finally:
            H.OCZEKIWANIE_NA_PODAGENTA_S = stare
        self.assertIn("przekazana", tekst)
        self.assertTrue(A.czeka_wiadomosc("s7", 1))


class WybudzenieTests(unittest.TestCase):
    """Czuwanie (hook Stop z asyncRewake) budzi bezczynną sesję główną zdarzeniem podagenta: koniec tury, błąd, prośba."""

    SZYBKO = {"okres_s": 0.05, "zbieranie_s": 0.2, "odstep_s": 0.6}
    ZMIENNE = ("DANACO_SUBAGENT", "DANACO_PARENT_SESSION", "DANACO_SUBAGENT_NUMBER")

    agent = StanAgentowTests.agent

    def setUp(self) -> None:
        StanAgentowTests.setUp(self)
        self.wpisy_dziennika: list[tuple] = []
        self.stary_dziennik = A.dziennik_hooka
        A.dziennik_hooka = lambda *a: self.wpisy_dziennika.append(a)
        self.stare_env = {k: os.environ.get(k) for k in self.ZMIENNE}
        for k in self.ZMIENNE:
            os.environ.pop(k, None)

    def tearDown(self) -> None:
        for k, v in self.stare_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        A.dziennik_hooka = self.stary_dziennik
        StanAgentowTests.tearDown(self)

    def czuwaj_w_tle(self, sesja: str, **opcje):
        """Czuwanie w wątku; zwraca (wątek, wynik: dict z polami tekst i czas zakończenia)."""
        import threading
        wynik: dict = {}

        def praca() -> None:
            wynik["tekst"] = A.czuwaj(sesja, **{**self.SZYBKO, **opcje})
            wynik["czas"] = time.time()
        watek = threading.Thread(target=praca, daemon=True)
        watek.start()
        return watek, wynik

    def interactive_client_pid(self) -> int:
        """PID procesu klienta bez `-p` w wierszu poleceń. Proces testu nie jest klientem: jego wiersz poleceń zależy od
        sposobu uruchomienia testów (np. `pytest -p no:cacheprovider` zawiera `-p`)."""
        proces = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], stdin=subprocess.DEVNULL)
        self.addCleanup(proces.wait)
        self.addCleanup(proces.kill)
        return proces.pid

    def koniec_tury(self, sesja: str, nr: int, **pola) -> float:
        katalog = A.katalog_agenta(sesja, nr)
        dane = A.czytaj_json(os.path.join(katalog, "agent.json"))
        chwila = time.time()
        dane.update({"stan": "gotowy", "wynik": "Zrobione.", "koniec_tury_ts": chwila, **pola})
        A.zapisz_json(os.path.join(katalog, "agent.json"), dane)
        return chwila

    def test_koniec_tury_budzi_sesje_w_ciagu_sekundy_i_raz(self) -> None:
        self.agent("w1", 1)
        watek, wynik = self.czuwaj_w_tle("w1")
        time.sleep(0.3)
        self.assertTrue(watek.is_alive(), "czuwanie nie może budzić, gdy agent pracuje")
        chwila = self.koniec_tury("w1", 1)
        watek.join(5)
        self.assertEqual(wynik["tekst"], "[danaco-agent] #1 opis zadania zakończył — odbierz agent_result 1")
        self.assertLess(wynik["czas"] - chwila, 1.0)
        self.assertEqual(A.powiadomienia("w1"), "", "zdarzenie dostarczone przez wybudzenie nie wraca przy kroku")
        self.assertEqual(self.wpisy_dziennika[0][1], "agenci-wybudzenie")

    def test_kilku_agentow_naraz_to_jedno_wybudzenie(self) -> None:
        for nr in (1, 2, 3):
            self.agent("w2", nr, opis=f"zadanie {nr}")
        watek, wynik = self.czuwaj_w_tle("w2")
        time.sleep(0.2)
        for nr in (1, 2, 3):
            self.koniec_tury("w2", nr, **({"stan": "blad", "blad": "padł"} if nr == 2 else {}))
            time.sleep(0.05)
        watek.join(5)
        self.assertEqual(wynik["tekst"].splitlines(), [
            "[danaco-agent] #1 zadanie 1 zakończył — odbierz agent_result 1",
            "[danaco-agent] #2 zadanie 2 zakończył z błędem — odbierz agent_result 2",
            "[danaco-agent] #3 zadanie 3 zakończył — odbierz agent_result 3"])

    def test_odstep_miedzy_wybudzeniami_i_brak_petli(self) -> None:
        self.agent("w3", 1)
        self.agent("w3", 2)
        self.koniec_tury("w3", 1)
        pierwsze = time.time()
        self.assertIn("#1", A.czuwaj("w3", **self.SZYBKO))
        # Wybudzona tura kończy się (Stop) i uruchamia nowe czuwanie: bez nowych zdarzeń nie budzi (brak pętli).
        koniec = time.time() + 0.8
        self.assertEqual(A.czuwaj("w3", zyje=lambda: time.time() < koniec, **self.SZYBKO), "")
        # Nowe zdarzenie tuż po wybudzeniu czeka na odstęp od poprzedniego wybudzenia.
        self.koniec_tury("w3", 2)
        drugie = A.czuwaj("w3", **{**self.SZYBKO, "odstep_s": 2.0})
        self.assertIn("#2", drugie)
        self.assertGreaterEqual(time.time() - pierwsze, 2.0)

    def test_hook_przy_kroku_i_czuwanie_nie_dubluja(self) -> None:
        self.agent("w4", 1, stan="gotowy", wynik="Gotowe.")
        self.assertIn("Podagent #1", A.powiadomienia("w4"))
        koniec = time.time() + 0.6
        self.assertEqual(A.czuwaj("w4", zyje=lambda: time.time() < koniec, **self.SZYBKO), "")

    def test_jedno_czuwanie_na_sesje_i_sesja_bez_agentow(self) -> None:
        self.agent("w5", 1)
        watek, wynik = self.czuwaj_w_tle("w5")
        time.sleep(0.2)
        start = time.time()
        self.assertEqual(A.czuwaj("w5", **self.SZYBKO), "")
        self.assertLess(time.time() - start, 1.5)
        self.assertEqual(A.czuwaj("bez-agentow", **self.SZYBKO), "")
        self.koniec_tury("w5", 1)
        watek.join(5)
        self.assertIn("#1", wynik["tekst"])

    def test_koniec_klienta_konczy_czuwanie_bez_wybudzenia(self) -> None:
        self.agent("w6", 1)
        zyje = {"tak": True}
        watek, wynik = self.czuwaj_w_tle("w6", zyje=lambda: zyje["tak"])
        time.sleep(0.2)
        zyje["tak"] = False
        watek.join(2)
        self.assertEqual(wynik["tekst"], "")

    def test_prosba_podagenta_budzi_i_widac_ja_w_wyniku(self) -> None:
        self.agent("w7", 4, opis="migracja bazy")
        with self.assertRaisesRegex(A.BladAgenta, "tylko dla podagenta"):
            A.zglos("czy mogę?")
        os.environ.update(DANACO_SUBAGENT="1", DANACO_PARENT_SESSION="w7", DANACO_SUBAGENT_NUMBER="4")
        self.assertIn("przekazane", A.zglos("Potrzebuję decyzji: kasować starą tabelę?"))
        tekst = A.czuwaj("w7", **self.SZYBKO)
        self.assertEqual(tekst, "[danaco-agent] #4 migracja bazy potrzebuje: Potrzebuję decyzji: kasować starą tabelę? "
                                "— odpowiedz agent_message 4")
        self.assertEqual(A.powiadomienia("w7"), "")
        self.assertIn("prośba do agenta głównego", A.opis_agenta(A.wczytaj("w7", 4)))
        A.zglos("druga sprawa")
        self.assertIn("potrzebuje decyzji: druga sprawa; odpowiedź: agent_message nr 4", A.powiadomienia("w7"))

    def test_hook_czuwania_kod_2_i_podagent_bez_czuwania(self) -> None:
        import contextlib
        import io
        self.agent("w8", 1, stan="gotowy", wynik="Gotowe.")
        stare = A.czuwaj
        A.czuwaj = lambda sesja, zyje=None, **_: stare(sesja, zyje=zyje or (lambda: True), **self.SZYBKO)
        klient = self.interactive_client_pid()
        try:
            bledy = io.StringIO()
            with contextlib.redirect_stderr(bledy):
                kod = H.obsluz_czuwanie({"session_id": "w8"}, klient=klient)
            self.assertEqual(kod, H.KOD_WYBUDZENIA)
            self.assertIn("[danaco-agent] #1", bledy.getvalue())
            os.environ["DANACO_SUBAGENT"] = "1"
            self.assertEqual(H.obsluz_czuwanie({"session_id": "w8"}, klient=klient), 0)
        finally:
            A.czuwaj = stare

    def test_app_session_relay_watches_instead_of_stop_hook(self) -> None:
        """`czuwaj --relay` trzyma zamek przekaźnika i budzi kodem 2; w tym czasie hook Stop tej sesji kończy się kodem 0
        bez czuwania (jedno zdarzenie raz, jeden odbiorca), a po zwolnieniu zamka hook czuwa jak dotąd."""
        import contextlib
        import io
        import threading
        self.agent("w9", 1, stan="gotowy", wynik="Gotowe.")
        klient = self.interactive_client_pid()
        wywolania, puszczone, w_czuwaniu = [], threading.Event(), threading.Event()
        stare = A.czuwaj

        def czuwaj(sesja, zyje=None, **_):
            wywolania.append(sesja)
            w_czuwaniu.set()
            puszczone.wait(10)
            return "[danaco-agent] #1 Cel zakończył — odbierz agent_result 1"

        A.czuwaj = czuwaj
        wynik, bledy = {}, io.StringIO()

        def relay_watch() -> None:
            with contextlib.redirect_stderr(bledy):
                wynik["kod"] = H.obsluz_czuwanie({"session_id": "w9"}, klient=klient, relay=True)

        watek = threading.Thread(target=relay_watch)
        try:
            watek.start()
            self.assertTrue(w_czuwaniu.wait(10))
            self.assertTrue(H.relay_is_watching(A.katalog_sesji("w9")))
            self.assertEqual(H.obsluz_czuwanie({"session_id": "w9"}, klient=klient), 0)  # hook Stop: czuwa przekaźnik
            self.assertEqual(H.obsluz_czuwanie({"session_id": "w9"}, klient=klient, relay=True), 0)  # drugi przekaźnik
            self.assertEqual(wywolania, ["w9"])
            puszczone.set()
            watek.join(10)
            self.assertEqual(wynik["kod"], H.KOD_WYBUDZENIA)
            self.assertIn("[danaco-agent] #1", bledy.getvalue())
            self.assertFalse(H.relay_is_watching(A.katalog_sesji("w9")))  # zamek zwolniony
            A.czuwaj = lambda sesja, zyje=None, **_: "[danaco-agent] #2 hook Stop"
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(H.obsluz_czuwanie({"session_id": "w9"}, klient=klient), H.KOD_WYBUDZENIA)
        finally:
            puszczone.set()
            A.czuwaj = stare

    def test_relay_without_agent_directory_does_not_watch(self) -> None:
        self.assertEqual(H.obsluz_czuwanie({"session_id": "bez-agentow-p"}, klient=self.interactive_client_pid(), relay=True), 0)
        self.assertFalse(H.relay_is_watching(A.katalog_sesji("bez-agentow-p")))

    def test_klient_zyje_po_czasie_startu(self) -> None:
        self.assertTrue(H._klient_zyje(os.getpid())())
        self.assertFalse(H._klient_zyje(2 ** 22 + 7)())

    def test_klient_wsadowy_bez_strumienia_nie_czuwa(self) -> None:
        self.assertFalse(H.klient_wsadowy(self.interactive_client_pid()))
        skrypt = "import sys, time; sys.stdin.read()"
        for argumenty, oczekiwane in ((["-p", "x"], True), (["-p", "--input-format", "stream-json"], False),
                                      (["--print", "--input-format=stream-json"], False), (["--resume", "x"], False)):
            proces = subprocess.Popen([sys.executable, "-c", skrypt, *argumenty], stdin=subprocess.PIPE)
            try:
                time.sleep(0.1)
                self.assertEqual(H.klient_wsadowy(proces.pid), oczekiwane, argumenty)
            finally:
                proces.communicate(b"")


class PoleceniaIZakazyTests(unittest.TestCase):
    def test_polecenia_agentow_w_tle(self) -> None:
        pary, reszta = P.rozpoznaj("/zespol-agenci-napisz 2 popraw plik")
        self.assertEqual(pary, [("zespol-agenci-napisz", "2 popraw plik")])
        self.assertEqual(P.POLECENIA["zespol-agenci-lista"][0], "agenci-tlo")
        self.assertEqual(P.POLECENIA["zespol-agenci-podglad"], ("agenci-tlo", "podglad"))
        self.assertEqual(P.POLECENIA["zespol-agenci-napisz"], ("agenci-tlo", "napisz"))
        for dawne in ("agent-lista", "agent-podglad", "agent-napisz", "agent-agent-lista"):
            self.assertNotIn(dawne, P.POLECENIA)
        self.assertEqual(P.rozpoznaj("/zespol-agenci-lista")[0], [("zespol-agenci-lista", "")])
        self.assertEqual(P.POLECENIA["blokada-agent-web-off"][0], "agent-blok")  # tryby agentów bez zmian

    def test_zakaz_kolejnych_agentow(self) -> None:
        for narzedzie in ("Agent", "mcp__danaco-agents__agent_run", "mcp__danaco-agents__agent_message"):
            self.assertTrue(R.blokada_drugiego_poziomu(narzedzie, {}, None), narzedzie)
            self.assertTrue(R.blokada_podagentow_narzedzie(narzedzie), narzedzie)
        for polecenie in ("claude -p 'zrób'", "/danaco-server/danaco-services/danaco-code-cli/bin/danaco-official-engine-production --resume x",
                          "danaco-code-cli-launcher --profile danaco-official/subagent-general-agent -- -p x"):
            self.assertTrue(R.blokada_drugiego_poziomu("Bash", {"command": polecenie}, polecenie), polecenie)
        self.assertIsNone(R.blokada_podagentow_narzedzie("mcp__danaco-agents__agent_result"))

    def test_podagent_rozpoznany_po_zmiennej(self) -> None:
        stara = os.environ.pop("DANACO_SUBAGENT", None)
        try:
            self.assertFalse(H.czy_podagent())
            os.environ["DANACO_SUBAGENT"] = "1"
            self.assertTrue(H.czy_podagent())
            self.assertEqual(H.powiadomienia_agentow("dowolna"), "")
        finally:
            os.environ.pop("DANACO_SUBAGENT", None)
            if stara is not None:
                os.environ["DANACO_SUBAGENT"] = stara


class ZegarProbny:
    """Podmiana modułu `time` w background_agents i state: czas płynie tylko na polecenie testu."""

    def __init__(self) -> None:
        self.t = 1_800_000_000.0

    def time(self) -> float:
        return self.t

    def __getattr__(self, nazwa):
        import time as prawdziwy
        return getattr(prawdziwy, nazwa)


@unittest.skip(POWOD_WYCOFANIA)
class StartyNarazTests(unittest.TestCase):
    """Zabezpieczenie przed nagłym uruchomieniem wielu agentów: 10 startów na sesję w oknie 60 s, dalsze za zgodą Danaco Official."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.zegar = ZegarProbny()
        self.stare = (A.baza, A.konto_systemowe, A.blokady_dla_podagenta, A.czekaj_na_konto, A.uruchom_runner, A.time, S.time,
                      os.environ.get("DANACO_WORK_STATE"))
        A.baza = lambda konto=None: os.path.join(self.tmp.name, "agenci")
        A.konto_systemowe = lambda: "admin"
        A.blokady_dla_podagenta = lambda sesja: ("sleep", "test")
        A.czekaj_na_konto = lambda sesja, nr, limit: A.wczytaj(sesja, nr)
        A.uruchom_runner = lambda katalog: os.getpid()
        A.time = S.time = self.zegar
        os.environ["DANACO_WORK_STATE"] = os.path.join(self.tmp.name, "stan")
        self.magazyn = S.Magazyn()

    def tearDown(self) -> None:
        (A.baza, A.konto_systemowe, A.blokady_dla_podagenta, A.czekaj_na_konto, A.uruchom_runner, A.time, S.time, stan) = self.stare
        if stan is None:
            os.environ.pop("DANACO_WORK_STATE", None)
        else:
            os.environ["DANACO_WORK_STATE"] = stan
        self.tmp.cleanup()

    def start(self, sesja: str = "sn1") -> dict:
        return A.uruchom(sesja, "ogolny", "zadanie")

    def starty(self, ile: int, sesja: str = "sn1") -> None:
        for _ in range(ile):
            self.start(sesja)

    def polecenie(self, tekst: str, sesja: str = "sn1") -> list[str]:
        pary, reszta = P.rozpoznaj(tekst)
        with self.magazyn.blokada():
            stan = self.magazyn.wczytaj(sesja)
            _, _, dodatki = H.zastosuj_polecenia(stan, sesja, pary, reszta)
            self.magazyn.zapisz(stan, None)
        return dodatki["danaco_official"]

    def test_dziesiec_w_oknie_przechodzi_jedenasty_odrzucony(self) -> None:
        konfig = A.konfiguracja()
        self.assertEqual((konfig["limit_naraz"], konfig["okno_naraz_s"]), (10, 60))
        self.starty(10)
        with self.assertRaisesRegex(A.BladAgenta, r"10 agentów.*limit 10.*/zespol-zgoda-on"):
            self.start()
        self.assertEqual(len(A.agenci_sesji("sn1")), 10)
        self.assertIn("AskUserQuestion", self.odmowa_tekst())

    def odmowa_tekst(self) -> str:
        try:
            self.start()
        except A.BladAgenta as blad:
            return str(blad)
        return ""

    def test_po_uplywie_okna_znow_przechodzi_okno_jest_przesuwne(self) -> None:
        for _ in range(5):
            self.start()
        self.zegar.t += 30
        self.starty(5)
        with self.assertRaises(A.BladAgenta):
            self.start()
        self.zegar.t += 31  # pierwsze 5 wypadło z okna (61 s), ostatnie 5 jeszcze w oknie (31 s)
        self.starty(5)
        with self.assertRaises(A.BladAgenta):
            self.start()
        self.zegar.t += 61
        self.start()

    def test_stopniowe_trzydziesci_startow_w_odstepach_przechodzi(self) -> None:
        for _ in range(30):
            self.start()
            self.zegar.t += 61
        self.assertEqual(len(A.agenci_sesji("sn1")), 30)

    def test_limit_dotyczy_jednej_sesji(self) -> None:
        self.starty(10, "sn1")
        self.starty(10, "sn2")
        with self.assertRaises(A.BladAgenta):
            self.start("sn1")
        with self.assertRaises(A.BladAgenta):
            self.start("sn2")

    def test_zgoda_n_pozwala_na_n_wiecej_i_sie_zuzywa(self) -> None:
        self.starty(10)
        komunikat = self.polecenie("/zespol-zgoda-on 3")
        self.assertIn("jeszcze 3 agentów", komunikat[0])
        self.starty(3)
        with self.assertRaises(A.BladAgenta):
            self.start()
        self.assertEqual(len(A.agenci_sesji("sn1")), 13)
        self.assertNotIn("zgoda", self.magazyn.wczytaj("sn1")["agenci"])

    def test_zgoda_wygasa_po_czasie(self) -> None:
        stara = A.konfiguracja
        konfig = {**stara(), "okno_naraz_s": 600}  # okno dłuższe niż zgoda: wygaśnięcie nie wynika z opróżnienia okna
        A.konfiguracja = lambda: konfig
        try:
            self.starty(10)
            self.polecenie("/zespol-zgoda-on 5 1")
            self.zegar.t += 59
            self.start()  # zgoda ważna (zostaje 4)
            self.zegar.t += 2  # 61 s od wydania
            with self.assertRaises(A.BladAgenta):
                self.start()
            self.assertNotIn("zgoda", self.magazyn.wczytaj("sn1")["agenci"])
        finally:
            A.konfiguracja = stara

    def test_domyslny_czas_zgody_to_15_minut(self) -> None:
        self.polecenie("/zespol-zgoda-on 2")
        zgoda = self.magazyn.wczytaj("sn1")["agenci"]["zgoda"]
        self.assertEqual(zgoda["pozostalo"], 2)
        self.assertEqual(zgoda["do"], self.zegar.t + 15 * 60)

    def test_zgoda_off_cofa(self) -> None:
        self.starty(10)
        self.polecenie("/zespol-zgoda-on 5")
        self.assertIn("cofnięta", self.polecenie("/zespol-zgoda-on-off")[0])
        with self.assertRaises(A.BladAgenta):
            self.start()
        self.assertIn("Nie było zgody", self.polecenie("/zespol-zgoda-on-off")[0])

    def test_bledne_uzycie_zgody_nic_nie_zmienia(self) -> None:
        for zle in ("/zespol-zgoda-on", "/zespol-zgoda-on abc", "/zespol-zgoda-on 0", "/zespol-zgoda-on 5 0", "/zespol-zgoda-on 5 10 3", "/zespol-zgoda-on 5000"):
            self.assertIn("Użycie", self.polecenie(zle)[0], zle)
        self.assertNotIn("zgoda", self.magazyn.wczytaj("sn1")["agenci"])

    def test_zgoda_jest_tylko_z_polecenia_hooka_a_nie_z_narzedzi_agenta(self) -> None:
        self.starty(10)
        with self.assertRaises(A.BladAgenta):
            A.uruchom("sn1", "ogolny", "/zespol-zgoda-on 50")
        self.assertNotIn("zgoda", self.magazyn.wczytaj("sn1")["agenci"])
        with self.assertRaises(A.BladAgenta):
            self.start()

    def test_wpisy_w_dzienniku_sesji_przy_odmowie_i_uzyciu_zgody(self) -> None:
        self.starty(10)
        with self.assertRaises(A.BladAgenta):
            self.start()
        self.polecenie("/zespol-zgoda-on 1")
        self.start()
        linie = "\n".join(S.ogon_dziennika(self.magazyn, "sn1", 50))
        self.assertIn("agenci-odmowa", linie)
        self.assertIn("agenci-zgoda-uzyta", linie)

    def test_odblokowanie_haslem_nie_daje_zgody(self) -> None:
        self.starty(10)
        self.assertTrue(self.odmowa_tekst())  # żadnego śladu zgody w stanie poza poleceniem /zespol-zgoda-on
        self.assertEqual(self.magazyn.wczytaj("sn1")["agenci"].get("zgoda"), None)

    def test_polecenia_zgody_w_rozpoznaniu_i_bez_wersji_dla_agentow(self) -> None:
        self.assertEqual(P.rozpoznaj("/zespol-zgoda-on 4 10")[0], [("agent-zgoda", "4 10")])
        self.assertEqual(P.rozpoznaj("/zespol-zgoda-on-off")[0], [("agent-zgoda-off", "")])
        self.assertNotIn("agent-agent-zgoda", P.POLECENIA)
        self.assertEqual(P.dla_agentow("/zespol-zgoda-on 2"), "/zespol-zgoda-on 2")


if __name__ == "__main__":
    unittest.main()
