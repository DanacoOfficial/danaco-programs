# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy agentów w tle: serwer MCP `danaco-agents-mcp`, stan i widoki w `background_agents.py`, polecenia i zakazy w hooku trybów pracy.

Uruchomienie: pytest z plikiem test_agents.py. Stan agentów leży w katalogu tymczasowym (podmiana `baza`), proces w tle i Code CLI nie są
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
from typing import ClassVar

REASON_RETIRED = "profile pomocnicze dawnego konta usunięte 17.10.2026 (decyzja Danaco Official: jedna konfiguracja na użytkownika); funkcja do przebudowy"
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(MCP))
import mcp_environment  # noqa: E402

ROOT = Path(mcp_environment.config_root())  # repozytorium konfiguracji: DANACO_CONFIG_ROOT albo /<serwer>/danaco-config
HOOK_SCRIPTS = ROOT / "danaco-server-config" / "hooks" / "work-mode" / "scripts"
sys.path[:0] = [str(MCP), str(HOOK_SCRIPTS)]

import commands as P
import event_handler as H
import rules as R
import state as S

import agent_display as D
import agent_registry as RG
import background_agents as A


class McpServerTests(unittest.TestCase):
    def test_tool_list_without_environment_variables(self) -> None:
        wejscie = "\n".join(json.dumps(m) for m in (
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})) + "\n"
        wynik = subprocess.run([sys.executable, str(MCP / "danaco-agents-mcp.py")], input=wejscie, capture_output=True, text=True,
                               env={"PATH": os.environ["PATH"]}, check=True)
        odpowiedzi = {json.loads(w)["id"]: json.loads(w) for w in wynik.stdout.splitlines()}
        nazwy = {t["name"] for t in odpowiedzi[2]["result"]["tools"]}
        self.assertEqual(nazwy, {"danaco_agent_start", "danaco_agent_result", "danaco_agent_send", "danaco_agent_stop", "danaco_agent_list"})
        polskie = {"typ", "zadanie", "opis", "katalog", "nr", "czekaj_s", "pelny", "tekst", "badacz", "wykonawca", "kontroler", "debuger"}
        for narzedzie in odpowiedzi[2]["result"]["tools"]:
            wlasciwosci = narzedzie["inputSchema"]["properties"]
            self.assertEqual(set(wlasciwosci) & polskie, set(), narzedzie["name"])
            self.assertEqual(set(wlasciwosci.get("role", {}).get("enum", [])) & polskie, set())
        self.assertEqual(odpowiedzi[1]["result"]["serverInfo"]["name"], "danaco-agents-mcp")

    def mcp_session(self, calls: list[tuple[str, dict]], env: dict | None = None) -> list[dict]:
        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                 {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        lines += [{"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call", "params": {"name": n, "arguments": a}}
                  for i, (n, a) in enumerate(calls)]
        wynik = subprocess.run([sys.executable, str(MCP / "danaco-agents-mcp.py")], input="\n".join(json.dumps(m) for m in lines) + "\n",
                               capture_output=True, text=True, env=env or {"PATH": os.environ["PATH"], "DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT": "1"}, check=True, timeout=60)
        return sorted((json.loads(w) for w in wynik.stdout.splitlines()), key=lambda r: r["id"])

    def test_tools_follow_code_cli_tool_pattern(self) -> None:
        """Nazwa z prefiksem do 64 znaków, opis krótki do 160 i długi do 2000 znaków, płaski schemat bez pól dodatkowych,
        opis każdego pola pełnym zdaniem, tytuł, adnotacje i schemat wyniku `danaco_agent_result`."""
        tools = self.mcp_session([])[1]["result"]["tools"]
        for tool in tools:
            with self.subTest(tool=tool["name"]):
                self.assertRegex(f"mcp__danaco-agents-mcp__{tool['name']}", r"^[a-zA-Z0-9_-]{1,64}$")
                self.assertTrue(tool["name"].startswith("danaco_agent_"))
                self.assertLessEqual(len(tool["description"]), 2000)
                self.assertLessEqual(len(tool["description"].split("\n", 1)[0]), 160)
                self.assertIn("# Instrukcje", tool["description"])
                self.assertIn("NIE", tool["description"])
                self.assertTrue(tool["title"])
                self.assertIn("readOnlyHint", tool["annotations"])
                self.assertIs(tool["inputSchema"]["additionalProperties"], False)
                for field, definition in tool["inputSchema"]["properties"].items():
                    self.assertRegex(definition["description"], r"^[A-ZĄĆĘŁŃÓŚŹŻ].*\.$", field)
        result_tool = next(t for t in tools if t["name"] == "danaco_agent_result")
        self.assertEqual(set(result_tool["outputSchema"]["required"]), {"number", "state", "message"})

    def test_invalid_arguments_and_retired_names_rejected(self) -> None:
        odpowiedzi = self.mcp_session([("danaco_agent_result", {"number": 1, "pelny": True}),
                                       ("danaco_agent_result", {"number": 1, "wait_s": 5000}),
                                       ("danaco_agent_start", {"task": "krótko"}),
                                       ("danaco_agent_list", {"state": "inny"}),
                                       ("agent_run", {"task": "x"})])
        for odpowiedz in odpowiedzi[2:6]:
            tekst = odpowiedz["result"]["content"][0]["text"].partition("\n")[2]
            self.assertTrue(odpowiedz["result"]["isError"], tekst)
            self.assertTrue(tekst.startswith("Błąd argumentów: ") and tekst.endswith("."), tekst)
        self.assertIn("Pola pelny nie należą do narzędzia", odpowiedzi[2]["result"]["content"][0]["text"])
        self.assertEqual(odpowiedzi[6]["error"]["code"], -32602)

    def test_agent_list_state_filter_accepts_error_starting_and_ready(self) -> None:
        """Enum `state` zachowuje dotychczasowe wartości i dodaje error (synonim failed), starting oraz ready."""
        nowe = ("error", "starting", "ready")
        odpowiedzi = self.mcp_session([("danaco_agent_list", {"state": stan}) for stan in nowe])
        pole = next(t for t in odpowiedzi[1]["result"]["tools"] if t["name"] == "danaco_agent_list")["inputSchema"]["properties"]["state"]
        self.assertEqual(pole["enum"], ["all", "working", "finished", "failed", "stopped", *nowe])
        self.assertIn("failed (obejmuje stan error)", pole["description"])
        for odpowiedz, stan in zip(odpowiedzi[2:], nowe):
            self.assertFalse(odpowiedz["result"]["isError"], odpowiedz)
            self.assertIn(f"w stanie {stan}: brak", odpowiedz["result"]["content"][0]["text"])

    @unittest.skip(REASON_RETIRED)
    def test_server_registry_and_subagent_profiles(self) -> None:
        rejestr = (MCP / "servers.tsv").read_text(encoding="utf-8")
        self.assertIn("danaco-agents-mcp\tdanaco-agents.py", rejestr)
        konfig = A.load_config()
        for wzorzec in konfig["miejsca"].values():
            for konto in konfig["konta"]:
                profile_dir = wzorzec.format(konto=konfig.get("przyrostki_miejsc", {}).get(konto, konto))
                katalog = ROOT / "danaco-users-config" / konto / profile_dir.split("/", 1)[1]
                self.assertTrue((katalog / "account.json").is_file(), profile_dir)
                narzedzia = json.loads((katalog / "tools.json").read_text(encoding="utf-8"))
                self.assertNotIn("Agent", narzedzia["builtin"], profile_dir)
                # Podagent ma serwer programów, ale nie ma żadnego narzędzia agentów (agent nie uruchamia agentów).
                self.assertEqual([n for n in narzedzia["mcp"] if n.startswith("mcp__danaco-agents-mcp__")], [], profile_dir)
                self.assertEqual(json.loads((katalog / "account.json").read_text(encoding="utf-8"))["account"], konto)


class AgentStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.pomiar = tempfile.TemporaryDirectory()
        self.rejestr = os.path.join(self.pomiar.name, "rejestr")
        self.stara_baza, self.stare_konto = A.base_dir, A.system_account
        self.stare_widoku = (RG.registry_dir, A.accounts_state_file, A.account_config_files)
        self.stare_srodowisko = {k: os.environ.pop(k) for k in ("DANACO_SUBAGENT", "CLAUDE_CODE_SESSION_ID") if k in os.environ}
        A.base_dir = lambda konto=None: self.tmp.name
        A.system_account = lambda: "danaco-official"
        RG.registry_dir = lambda: self.rejestr
        A.accounts_state_file = lambda: os.path.join(self.pomiar.name, "state.json")
        A.account_config_files = lambda: [os.path.join(self.pomiar.name, "config.json")]

    def tearDown(self) -> None:
        A.base_dir, A.system_account = self.stara_baza, self.stare_konto
        RG.registry_dir, A.accounts_state_file, A.account_config_files = self.stare_widoku
        os.environ.update(self.stare_srodowisko)
        self.tmp.cleanup()
        self.pomiar.cleanup()

    def account_measurement(self, wpisy: dict, wiek_s: float = 0, etykiety: dict | None = None, max_wiek_s: int = 900) -> None:
        """Mock state.json (ułamki wykorzystania) i config.json (etykiety) kont modelu."""
        czas = int(time.time() - wiek_s)
        stan = {"updated_at": czas, "accounts": {k: dict(v, checked_at=czas) for k, v in wpisy.items()}}
        with open(os.path.join(self.pomiar.name, "state.json"), "w", encoding="utf-8") as plik:
            json.dump(stan, plik)
        with open(os.path.join(self.pomiar.name, "config.json"), "w", encoding="utf-8") as plik:
            json.dump({"labels": etykiety or {}, "max_state_age_s": max_wiek_s}, plik)

    def account_agent(self, konto: str, sesja: str, nr: int, **pola) -> None:
        """Wpis agenta innego konta w rejestrze wszystkich sesji (dla licznika M)."""
        dane = {"nr": nr, "id": f"{konto}-{nr}", "sesja": sesja, "typ": "ogolny", "model": "m", "opis": "cel", "stan": "pracuje",
                "start": A.teraz(), "koniec": None, "konto_systemowe": konto, "pid_runnera": os.getpid(), **pola}
        RG.ensure_dir()
        RG.write_json_atomic(RG.entry_path(A.registry_key(dane)), RG.entry_from_agent(A.registry_key(dane), dane))

    def agent(self, sesja: str, nr: int, **pola) -> str:
        katalog = A.agent_dir(sesja, nr)
        os.makedirs(os.path.join(katalog, "skrzynka"), exist_ok=True)
        dane = {"nr": nr, "id": f"id-{nr}", "sesja": sesja, "typ": "rozpoznanie", "miejsce": "danaco-official/subagent-research-agent",
                "model": "claude-sonnet-5-5", "opis": "opis zadania", "zadanie": "zadanie", "stan": "pracuje", "start": A.teraz(),
                "koniec": None, "konto_systemowe": "danaco-official", "uid": os.getuid(), "konto_modelu": "account-2", "konto_modelu_sesji": "account-3",
                "ostatni_krok": "narzędzie Read: plik", "wynik": "", "blad": "", "tur": 0, "pid_runnera": os.getpid(), "pid_procesu": None}
        dane.update(pola)
        A.write_json(os.path.join(katalog, "agent.json"), dane)
        return katalog

    def test_session_normalization_as_in_hook(self) -> None:
        for sesja in ("653e670e-aaaa-bbbb", "a/b c:d", "..ukryta", "x" * 200, ""):
            self.assertEqual(A.safe_session(sesja), S.safe_session(sesja))

    def test_list_and_preview(self) -> None:
        katalog = self.agent("s1", 1)
        with open(os.path.join(katalog, "przebieg.jsonl"), "w", encoding="utf-8") as plik:
            plik.write(json.dumps({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Read", "input": {"file_path": "/x/README.md"}}]}}) + "\n")
            plik.write(json.dumps({"type": "user", "message": {"content": [
                {"type": "tool_result", "content": "treść pliku"}]}}) + "\n")
        lista = A.list_text("s1")
        self.assertIn("#1", lista)
        self.assertIn("account-2", lista)
        podglad = A.preview_text("s1", 1)
        self.assertIn("narzędzie Read: /x/README.md", podglad)
        self.assertIn("wynik narzędzia: treść pliku", podglad)
        self.assertIn("brak", A.list_text("inna"))

    def test_dead_process_is_error(self) -> None:
        self.agent("s2", 1, pid_runnera=2 ** 22 + 7)
        self.assertEqual(A.load("s2", 1)["stan"], "blad")

    def test_notification_once(self) -> None:
        self.agent("s3", 1, stan="gotowy", koniec=A.teraz(), wynik="gotowy wynik")
        self.assertIn("gotowy wynik", A.notifications("s3"))
        self.assertEqual(A.notifications("s3"), "")

    def test_notification_is_one_line_with_first_sentence(self) -> None:
        dlugi = "Zrobione: zmieniono trzy pliki. " + "Szczegóły drugiego zdania. " * 400 + "\n" + "kolejny wiersz\n" * 100
        self.agent("s3a", 2, stan="gotowy", koniec=A.teraz(), wynik=dlugi)
        tekst = A.notifications("s3a")
        self.assertEqual(tekst, "Podagent #2 — opis zadania — zakończył: Zrobione: zmieniono trzy pliki.; wynik: danaco_agent_result nr 2")
        self.assertEqual(len(tekst.splitlines()), 1)

    def test_notification_first_sentence_at_most_160_chars(self) -> None:
        self.agent("s3b", 1, stan="gotowy", koniec=A.teraz(), wynik="# " + "a" * 500)
        tresc = A.notifications("s3b").split(": ", 1)[1].rsplit("; wynik:", 1)[0]
        self.assertLessEqual(len(tresc), 160)
        self.assertTrue(tresc.endswith("…"))

    def test_notification_error_marked_by_state(self) -> None:
        self.agent("s3c", 1, stan="blad", koniec=A.teraz(), blad="proces padł. Szczegóły dalej.")
        self.assertEqual(A.notifications("s3c"),
                         "Podagent #1 — opis zadania — zakończył (błąd): proces padł.; wynik: danaco_agent_result nr 1")

    def test_truncated_result_and_file_with_full_result(self) -> None:
        pelny = "\n".join(f"wiersz {i}" for i in range(300))
        self.agent("s3d", 1, stan="gotowy", koniec=A.teraz(), wynik=pelny)
        skrocony = A.agent_description(A.load("s3d", 1))
        self.assertIn("wiersz 39", skrocony)
        self.assertNotIn("wiersz 40\n", skrocony)
        self.assertIn("skrócony do 40 wierszy / 4000 znaków", skrocony)
        sciezka = os.path.join(A.agent_dir("s3d", 1), "wynik.txt")
        self.assertIn(sciezka, skrocony)
        with open(sciezka, encoding="utf-8") as plik:
            self.assertEqual(plik.read(), pelny)
        self.assertEqual(oct(os.stat(sciezka).st_mode & 0o777), "0o600")
        calosc = A.agent_description(A.load("s3d", 1), True, True)
        self.assertIn("wiersz 299", calosc)
        self.assertNotIn("skrócony", calosc)

    def test_result_truncated_to_4000_chars(self) -> None:
        self.agent("s3e", 1, stan="gotowy", koniec=A.teraz(), wynik="x" * 9000)
        skrocony = A.agent_description(A.load("s3e", 1))
        self.assertLessEqual(max(len(w) for w in skrocony.splitlines()), 4000)

    def test_short_result_without_truncation_note(self) -> None:
        self.agent("s3f", 1, stan="gotowy", koniec=A.teraz(), wynik="krótko")
        opis = A.agent_description(A.load("s3f", 1))
        self.assertIn("krótko", opis)
        self.assertNotIn("skrócony", opis)

    def test_notification_goal_cut_to_80_chars(self) -> None:
        self.agent("s3g", 1, stan="gotowy", koniec=A.teraz(), wynik="Gotowe.", opis="c" * 200)
        tekst = A.notifications("s3g")
        cel = tekst.split(" — ")[1]
        self.assertEqual(len(cel), 80)
        self.assertTrue(cel.endswith("…"))
        self.assertEqual(len(tekst.splitlines()), 1)

    def test_goal_is_first_message_line(self) -> None:
        self.agent("s8", 1, opis="Naprawa widoku listy", zadanie="Pełna treść zadania\ndruga linia")
        uruchom = A.agent_description(A.load("s8", 1), False, z_zadaniem=True).splitlines()
        self.assertEqual(uruchom[0], "cel: Naprawa widoku listy")
        self.assertEqual(uruchom[1:3], ["zadanie: Pełna treść zadania", "  druga linia"])
        for narzedzie in (A.agent_description(A.load("s8", 1)), A.agent_description(A.load("s8", 1), False, wiadomosc="dopisek")):
            self.assertTrue(narzedzie.startswith("cel: Naprawa widoku listy\n"))
        wiersze = uruchom[3:]
        self.assertTrue(wiersze[0].startswith("podagent: #1 (w tej sesji pracuje: 1, na serwerze łącznie: "), wiersze[0])
        self.assertTrue(wiersze[0].endswith(" | typ: rozpoznanie | stan: pracuje"))
        self.assertTrue(wiersze[1].startswith("konto: account-2 ("), wiersze[1])
        self.assertTrue(wiersze[1].endswith(" | model: Danaco Agent [danaco-agent-5-0] | konto systemowe: danaco-official"), wiersze[1])
        self.assertNotIn("sonnet", "\n".join(uruchom))  # widok domyślny bez nazwy modelu dostawcy
        pelny = A.agent_description(A.load("s8", 1), True, True).splitlines()
        self.assertTrue(any(" | model: Danaco Agent [danaco-agent-5-0] | poziom: sonnet-5-5 | konto systemowe: " in wiersz for wiersz in pelny), pelny)
        self.assertRegex(wiersze[2], r"^proces: w tle \d+, Code CLI - \| czas: \d+:\d\d \| tur: 0$")
        self.assertEqual(wiersze[3], "ostatni krok: narzędzie Read: plik")

    def test_task_that_is_a_path_shows_the_path(self) -> None:
        for nr, zadanie in enumerate(("/danaco-kvm-gra2/work/zadanie-12.md", "Przeczytaj i wykonaj zadanie z pliku /danaco-kvm-gra2/work/zadanie-12.md."), 1):
            self.agent("s9", nr, zadanie=zadanie, opis="Zadanie z pliku")
            self.assertIn("\nzadanie: /danaco-kvm-gra2/work/zadanie-12.md\n", A.agent_description(A.load("s9", nr), False, z_zadaniem=True))
        self.agent("s9", 3, zadanie="Zmień plik /etc/hosts i sprawdź usługę", opis="Zmiana")
        self.assertIn("\nzadanie: Zmień plik /etc/hosts i sprawdź usługę\n", A.agent_description(A.load("s9", 3), False, z_zadaniem=True))
        self.assertIsNone(D.file_reference("dwa wiersze\n/danaco-kvm-gra2/x/y.md"))

    def test_account_as_domain_from_labels_and_name_without_label(self) -> None:
        wpisy = {"account-2": {"util_5h": 0.12, "util_7d": 0.634}, "account-3": {"util_5h": 1.0, "util_7d": 0.0}}
        self.account_measurement(wpisy, etykiety={"account-2": "danaco.pl", "account-3": ""})
        self.agent("s10", 1, konto_modelu="account-2")
        self.agent("s10", 2, konto_modelu="account-3")
        self.assertIn("\nkonto: @danaco.pl (5 h: pozostało 88 %, tydzień: pozostało 37 %) | model:", A.agent_description(A.load("s10", 1)))
        self.assertIn("\nkonto: account-3 (5 h: pozostało 0 %, tydzień: pozostało 100 %) | model:", A.agent_description(A.load("s10", 2)))
        self.assertEqual(D.account_label("account-9", {"labels": {}}), "account-9")
        self.assertEqual(D.account_label("account-9", {"labels": {"account-9": "@x.pl"}}), "@x.pl")

    def test_labels_from_labels_json_next_to_config(self) -> None:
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

    def test_limit_no_measurement_and_measurement_from_minutes_ago(self) -> None:
        self.agent("s11", 1, konto_modelu="account-2")
        self.assertIn("konto: account-2 (limit: brak pomiaru)", A.agent_description(A.load("s11", 1)))
        self.account_measurement({"account-2": {"util_5h": 0.5, "util_7d": 0.25}}, wiek_s=1230)
        self.assertIn("konto: account-2 (5 h: pozostało 50 %, tydzień: pozostało 75 %, pomiar sprzed 20 min)", A.agent_description(A.load("s11", 1)))
        self.account_measurement({"account-2": {"util_5h": 0.5, "util_7d": 0.25}}, wiek_s=100)
        self.assertNotIn("pomiar sprzed", A.agent_description(A.load("s11", 1)))
        self.agent("s11", 2, konto_modelu=None)
        self.assertIn("konto: wybór konta w toku", A.agent_description(A.load("s11", 2)))

    def test_session_and_server_counters_from_registry(self) -> None:
        for nr in (1, 2):
            self.agent("s12", nr)
            RG.sync(A.registry_key(A.load("s12", nr)), A.load("s12", nr))
        self.agent("s12", 3, stan="gotowy", koniec=A.teraz())
        RG.sync(A.registry_key(A.load("s12", 3)), A.load("s12", 3))
        self.account_agent("danaco-nexus-agent", "inna", 1)
        self.account_agent("danaco-nexus-agent", "inna", 2, stan="gotowy")
        self.account_agent("danaco-hub", "martwy", 1, pid_runnera=2 ** 22 + 5)
        opis = A.agent_description(A.load("s12", 1))
        self.assertIn("podagent: #1 (w tej sesji pracuje: 2, na serwerze łącznie: 3) | typ:", opis)
        self.assertNotIn("sesje niedostępne", opis)
        self.assertEqual(RG.running_count(), 3)

    def test_message_in_response_and_file_path(self) -> None:
        katalog = self.agent("s13", 1, zadanie="zadanie")
        A.append_message(katalog, "agent główny", "zadanie")
        A.append_message(katalog, "Danaco Official", "Dopisz test układu.")
        A.append_message(katalog, "agent główny", "/danaco-kvm-gra2/work/poprawka.md")
        dane = A.load("s13", 1)
        wiadomosci = A.agent_messages(dane, 3)
        self.assertEqual([w["tekst"] for w in wiadomosci], ["Dopisz test układu.", "/danaco-kvm-gra2/work/poprawka.md"])
        odpowiedz = A.agent_description(dane, False, wiadomosc="Zrób jeszcze to.")
        self.assertRegex(odpowiedz.splitlines()[1], r"^wiadomość \(od agent główny, \d\d:\d\d UTC\): Zrób jeszcze to\.$")
        self.assertNotIn("\nzadanie:", odpowiedz)
        podglad = A.preview_text("s13", 1)
        self.assertRegex(podglad, r"wiadomość \(od Danaco Official, [\d:]+ UTC\): Dopisz test układu\.")
        self.assertRegex(podglad, r"wiadomość \(od agent główny, [\d:]+ UTC\): /danaco-kvm-gra2/work/poprawka\.md")
        self.assertTrue(podglad.startswith("cel: opis zadania\nzadanie: zadanie\n"))

    def test_list_is_three_line_blocks_with_counters(self) -> None:
        self.account_measurement({"account-2": {"util_5h": 0.2, "util_7d": 0.4}}, etykiety={"account-2": "danaco.pl"})
        self.agent("s14", 1, opis="Pierwszy cel", zadanie="Pierwszy cel")
        self.agent("s14", 2, stan="gotowy", koniec=A.teraz(), opis="Drugi cel", zadanie="x" * 300, ostatni_krok="koniec")
        self.agent("s14", 3, opis="Trzeci cel", zadanie="/danaco-kvm-gra2/work/trzeci.md")
        naglowek, *bloki = A.list_text("s14").split("\n\n")
        self.assertEqual(naglowek, "Podagenci tej sesji: 3 (w tej sesji pracuje: 2, na serwerze łącznie: 0)")
        self.assertEqual(len(bloki), 4)
        for blok in bloki[:3]:
            self.assertEqual(len(blok.splitlines()), 3, blok)
        pierwszy, drugi, trzeci = (b.splitlines() for b in bloki[:3])
        self.assertEqual(pierwszy[0], "cel: Pierwszy cel")
        self.assertEqual(drugi[0], "cel: Drugi cel | zadanie: " + "x" * 99 + "…")
        self.assertEqual(trzeci[0], "cel: Trzeci cel | zadanie: /danaco-kvm-gra2/work/trzeci.md")
        self.assertRegex(pierwszy[1], r"^podagent: #1 \| typ: rozpoznanie \| stan: pracuje \| konto: @danaco\.pl "
                                       r"\(5 h: pozostało 80 %, tydzień: pozostało 60 %\) \| czas: \d+:\d\d$")
        self.assertEqual(drugi[2], "ostatni krok: koniec")
        self.assertTrue(bloki[3].startswith("Przebieg:"))

    def test_message_to_live_and_resume_of_finished(self) -> None:
        zywy = self.agent("s4", 1)
        dane = A.message("s4", 1, "zrób jeszcze to")
        self.assertFalse(dane["_wznowiony"])
        self.assertTrue(A.has_pending_message("s4", 1))
        self.assertTrue(any(n.endswith(".json") for n in os.listdir(os.path.join(zywy, "skrzynka"))))
        uruchomione = []
        stary = A.launch_runner
        A.launch_runner = lambda katalog: uruchomione.append(katalog) or os.getpid()
        try:
            self.agent("s4", 2, stan="gotowy", koniec=A.teraz(), pid_runnera=2 ** 22 + 9, sesja_zalozona=True, sesja_cli="id-2")
            dane = A.message("s4", 2, "wznów")
        finally:
            A.launch_runner = stary
        self.assertTrue(dane["_wznowiony"])
        self.assertEqual(uruchomione, [A.agent_dir("s4", 2)])
        with self.assertRaises(A.AgentError):
            A.message("s4", 1, "   ")
        with self.assertRaises(A.AgentError):
            A.message("s4", 99, "nie ma takiego")

    @unittest.skip(REASON_RETIRED)
    def test_concurrent_limit_and_validation(self) -> None:
        # Limit pochodzi z agents.json (decyzja Danaco Official: 1000); test podstawia mały limit, żeby nie zakładać 1000 agentów.
        self.assertEqual(A.load_config()["limit_jednoczesnych"], 1000)
        limit = 3
        for nr in range(1, limit + 1):
            self.agent("s5", nr)
        stare = (A.subagent_locks, A.wait_for_model_account, A.load_config)
        konfig_pelna = A.load_config()
        A.subagent_locks = lambda sesja: ("sleep", "test")
        A.wait_for_model_account = lambda sesja, nr, limit: A.load(sesja, nr)
        A.load_config = lambda: {**konfig_pelna, "limit_jednoczesnych": limit}
        try:
            with self.assertRaisesRegex(A.AgentError, f"Limit {limit}"):
                A.launch("s5", "ogolny", "zadanie")
            with self.assertRaisesRegex(A.AgentError, "Nieznany typ"):
                A.launch("s6", "nieznany", "zadanie")
            with self.assertRaisesRegex(A.AgentError, "niedozwolony"):
                A.launch("s6", "ogolny", "zadanie", model="gpt-x")
            with self.assertRaisesRegex(A.AgentError, "wyłącznie na modelu claude-opus-5-5"):
                A.launch("s6", "weryfikator", "zadanie", model="claude-sonnet-5-5")
            with self.assertRaisesRegex(A.AgentError, "puste"):
                A.launch("s6", "ogolny", "  ")
        finally:
            A.subagent_locks, A.wait_for_model_account, A.load_config = stare

    def test_agents_command_view_in_hook(self) -> None:
        self.agent("s7", 1, stan="gotowy", koniec=A.teraz(), wynik="odpowiedź podagenta")
        self.assertIn("#1", H.background_agents_view("s7", "lista", ""))
        self.assertIn("Składnia polecenia: /ses-agent-logs", H.background_agents_view("s7", "podglad", ""))
        self.assertIn("Składnia polecenia: /ses-agent-send", H.background_agents_view("s7", "napisz", "1"))
        self.assertIn("nie istnieje", H.background_agents_view("s7", "podglad", "5"))
        stare = H.SUBAGENT_WAIT_S
        H.SUBAGENT_WAIT_S = 0
        try:
            tekst = H.background_agents_view("s7", "napisz", "1 dopisz coś")
        finally:
            H.SUBAGENT_WAIT_S = stare
        self.assertIn("przekazana", tekst)
        self.assertTrue(A.has_pending_message("s7", 1))


class WakeupTests(unittest.TestCase):
    """Czuwanie (hook Stop z asyncRewake) budzi bezczynną sesję główną zdarzeniem podagenta: koniec tury, błąd, prośba."""

    SZYBKO: ClassVar[dict[str, float]] = {"okres_s": 0.05, "zbieranie_s": 0.2, "odstep_s": 0.6}
    VARIABLES = ("DANACO_SUBAGENT", "DANACO_PARENT_SESSION", "DANACO_SUBAGENT_NUMBER")

    agent = AgentStateTests.agent

    def setUp(self) -> None:
        AgentStateTests.setUp(self)
        self.wpisy_dziennika: list[tuple] = []
        self.stary_dziennik = A.hook_log
        A.hook_log = lambda *a: self.wpisy_dziennika.append(a)
        self.stare_env = {k: os.environ.get(k) for k in self.VARIABLES}
        for k in self.VARIABLES:
            os.environ.pop(k, None)

    def tearDown(self) -> None:
        for k, v in self.stare_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        A.hook_log = self.stary_dziennik
        AgentStateTests.tearDown(self)

    def watch_in_background(self, sesja: str, **opcje):
        """Czuwanie w wątku; zwraca (wątek, wynik: dict z polami tekst i czas zakończenia)."""
        import threading
        wynik: dict = {}

        def praca() -> None:
            wynik["tekst"] = A.watch(sesja, **{**self.SZYBKO, **opcje})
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

    def turn_end(self, sesja: str, nr: int, **pola) -> float:
        katalog = A.agent_dir(sesja, nr)
        dane = A.read_json(os.path.join(katalog, "agent.json"))
        chwila = time.time()
        dane.update({"stan": "gotowy", "wynik": "Zrobione.", "koniec_tury_ts": chwila, **pola})
        A.write_json(os.path.join(katalog, "agent.json"), dane)
        return chwila

    def test_turn_end_wakes_session_within_second_and_once(self) -> None:
        self.agent("w1", 1)
        watek, wynik = self.watch_in_background("w1")
        time.sleep(0.3)
        self.assertTrue(watek.is_alive(), "czuwanie nie może budzić, gdy agent pracuje")
        chwila = self.turn_end("w1", 1)
        watek.join(5)
        self.assertEqual(wynik["tekst"], "[danaco-agent] #1 opis zadania zakończył — odbierz danaco_agent_result 1")
        self.assertLess(wynik["czas"] - chwila, 1.0)
        self.assertEqual(A.notifications("w1"), "", "zdarzenie dostarczone przez wybudzenie nie wraca przy kroku")
        self.assertEqual(self.wpisy_dziennika[0][1], "agenci-wybudzenie")

    def test_several_agents_at_once_give_one_wakeup(self) -> None:
        for nr in (1, 2, 3):
            self.agent("w2", nr, opis=f"zadanie {nr}")
        watek, wynik = self.watch_in_background("w2")
        time.sleep(0.2)
        for nr in (1, 2, 3):
            self.turn_end("w2", nr, **({"stan": "blad", "blad": "padł"} if nr == 2 else {}))
            time.sleep(0.05)
        watek.join(5)
        self.assertEqual(wynik["tekst"].splitlines(), [
            "[danaco-agent] #1 zadanie 1 zakończył — odbierz danaco_agent_result 1",
            "[danaco-agent] #2 zadanie 2 zakończył z błędem — odbierz danaco_agent_result 2",
            "[danaco-agent] #3 zadanie 3 zakończył — odbierz danaco_agent_result 3"])

    def test_interval_between_wakeups_and_no_loop(self) -> None:
        self.agent("w3", 1)
        self.agent("w3", 2)
        self.turn_end("w3", 1)
        pierwsze = time.time()
        self.assertIn("#1", A.watch("w3", **self.SZYBKO))
        # Wybudzona tura kończy się (Stop) i uruchamia nowe czuwanie: bez nowych zdarzeń nie budzi (brak pętli).
        koniec = time.time() + 0.8
        self.assertEqual(A.watch("w3", zyje=lambda: time.time() < koniec, **self.SZYBKO), "")
        # Nowe zdarzenie tuż po wybudzeniu czeka na odstęp od poprzedniego wybudzenia.
        self.turn_end("w3", 2)
        drugie = A.watch("w3", **{**self.SZYBKO, "odstep_s": 2.0})
        self.assertIn("#2", drugie)
        self.assertGreaterEqual(time.time() - pierwsze, 2.0)

    def test_hook_on_step_and_watch_do_not_duplicate(self) -> None:
        self.agent("w4", 1, stan="gotowy", wynik="Gotowe.")
        self.assertIn("Podagent #1", A.notifications("w4"))
        koniec = time.time() + 0.6
        self.assertEqual(A.watch("w4", zyje=lambda: time.time() < koniec, **self.SZYBKO), "")

    def test_one_watch_per_session_and_session_without_agents(self) -> None:
        self.agent("w5", 1)
        watek, wynik = self.watch_in_background("w5")
        time.sleep(0.2)
        start = time.time()
        self.assertEqual(A.watch("w5", **self.SZYBKO), "")
        self.assertLess(time.time() - start, 1.5)
        self.assertEqual(A.watch("bez-agentow", **self.SZYBKO), "")
        self.turn_end("w5", 1)
        watek.join(5)
        self.assertIn("#1", wynik["tekst"])

    def test_client_end_ends_watch_without_wakeup(self) -> None:
        self.agent("w6", 1)
        zyje = {"tak": True}
        watek, wynik = self.watch_in_background("w6", zyje=lambda: zyje["tak"])
        time.sleep(0.2)
        zyje["tak"] = False
        watek.join(2)
        self.assertEqual(wynik["tekst"], "")

    def test_subagent_request_wakes_and_is_visible_in_result(self) -> None:
        self.agent("w7", 4, opis="migracja bazy")
        with self.assertRaisesRegex(A.AgentError, "tylko dla podagenta"):
            A.zglos("czy mogę?")
        os.environ.update(DANACO_SUBAGENT="1", DANACO_PARENT_SESSION="w7", DANACO_SUBAGENT_NUMBER="4")
        self.assertIn("przekazane", A.zglos("Potrzebuję decyzji: kasować starą tabelę?"))
        tekst = A.watch("w7", **self.SZYBKO)
        self.assertEqual(tekst, "[danaco-agent] #4 migracja bazy potrzebuje: Potrzebuję decyzji: kasować starą tabelę? "
                                "— odpowiedz danaco_agent_send 4")
        self.assertEqual(A.notifications("w7"), "")
        self.assertIn("prośba do agenta głównego", A.agent_description(A.load("w7", 4)))
        A.zglos("druga sprawa")
        self.assertIn("potrzebuje decyzji: druga sprawa; odpowiedź: danaco_agent_send nr 4", A.notifications("w7"))

    def test_watch_hook_code_2_and_subagent_without_watch(self) -> None:
        import contextlib
        import io
        self.agent("w8", 1, stan="gotowy", wynik="Gotowe.")
        stare = A.watch
        A.watch = lambda sesja, zyje=None, **_: stare(sesja, zyje=zyje or (lambda: True), **self.SZYBKO)
        klient = self.interactive_client_pid()
        try:
            bledy = io.StringIO()
            with contextlib.redirect_stderr(bledy):
                kod = H.handle_watch({"session_id": "w8"}, klient=klient)
            self.assertEqual(kod, H.WAKEUP_CODE)
            self.assertIn("[danaco-agent] #1", bledy.getvalue())
            os.environ["DANACO_SUBAGENT"] = "1"
            self.assertEqual(H.handle_watch({"session_id": "w8"}, klient=klient), 0)
        finally:
            A.watch = stare

    def test_app_session_relay_watches_instead_of_stop_hook(self) -> None:
        """`czuwaj --relay` trzyma zamek relay i budzi kodem 2; w tym czasie hook Stop tej sesji kończy się kodem 0
        bez czuwania (jedno zdarzenie raz, jeden odbiorca), a po zwolnieniu zamka hook czuwa jak dotąd."""
        import contextlib
        import io
        import threading
        self.agent("w9", 1, stan="gotowy", wynik="Gotowe.")
        klient = self.interactive_client_pid()
        wywolania, puszczone, w_czuwaniu = [], threading.Event(), threading.Event()
        stare = A.watch

        def watch(sesja, zyje=None, **_):
            wywolania.append(sesja)
            w_czuwaniu.set()
            puszczone.wait(10)
            return "[danaco-agent] #1 Cel zakończył — odbierz danaco_agent_result 1"

        A.watch = watch
        wynik, bledy = {}, io.StringIO()

        def relay_watch() -> None:
            with contextlib.redirect_stderr(bledy):
                wynik["kod"] = H.handle_watch({"session_id": "w9"}, klient=klient, relay=True)

        watek = threading.Thread(target=relay_watch)
        try:
            watek.start()
            self.assertTrue(w_czuwaniu.wait(10))
            self.assertTrue(H.relay_is_watching(A.session_dir("w9")))
            self.assertEqual(H.handle_watch({"session_id": "w9"}, klient=klient), 0)  # hook Stop: czuwa relay
            self.assertEqual(H.handle_watch({"session_id": "w9"}, klient=klient, relay=True), 0)  # drugi relay
            self.assertEqual(wywolania, ["w9"])
            puszczone.set()
            watek.join(10)
            self.assertEqual(wynik["kod"], H.WAKEUP_CODE)
            self.assertIn("[danaco-agent] #1", bledy.getvalue())
            self.assertFalse(H.relay_is_watching(A.session_dir("w9")))  # zamek zwolniony
            A.watch = lambda sesja, zyje=None, **_: "[danaco-agent] #2 hook Stop"
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(H.handle_watch({"session_id": "w9"}, klient=klient), H.WAKEUP_CODE)
        finally:
            puszczone.set()
            A.watch = stare

    def test_relay_without_agent_directory_does_not_watch(self) -> None:
        self.assertEqual(H.handle_watch({"session_id": "bez-agentow-p"}, klient=self.interactive_client_pid(), relay=True), 0)
        self.assertFalse(H.relay_is_watching(A.session_dir("bez-agentow-p")))

    def test_client_alive_after_start_time(self) -> None:
        self.assertTrue(H._client_alive(os.getpid())())
        self.assertFalse(H._client_alive(2 ** 22 + 7)())

    def test_batch_client_without_stream_does_not_watch(self) -> None:
        self.assertFalse(H.is_batch_client(self.interactive_client_pid()))
        skrypt = "import sys, time; sys.stdin.read()"
        for argumenty, oczekiwane in ((["-p", "x"], True), (["-p", "--input-format", "stream-json"], False),
                                      (["--print", "--input-format=stream-json"], False), (["--resume", "x"], False)):
            proces = subprocess.Popen([sys.executable, "-c", skrypt, *argumenty], stdin=subprocess.PIPE)
            try:
                time.sleep(0.1)
                self.assertEqual(H.is_batch_client(proces.pid), oczekiwane, argumenty)
            finally:
                proces.communicate(b"")


class CommandsAndProhibitionsTests(unittest.TestCase):
    def test_background_agent_commands(self) -> None:
        pary, _reszta = P.rozpoznaj("/team-agents-write 2 popraw plik")
        self.assertEqual(pary, [("team-agents-write", "2 popraw plik")])
        self.assertEqual(P.COMMANDS["team-agents-list"][0], "agenci-tlo")
        self.assertEqual(P.COMMANDS["team-agents-preview"], ("agenci-tlo", "podglad"))
        self.assertEqual(P.COMMANDS["team-agents-write"], ("agenci-tlo", "napisz"))
        for dawne in ("agent-lista", "agent-podglad", "agent-napisz", "agent-agent-lista"):
            self.assertNotIn(dawne, P.COMMANDS)
        self.assertEqual(P.rozpoznaj("/team-agents-list")[0], [("team-agents-list", "")])
        self.assertEqual(P.COMMANDS["danaco-subagent-web-off"][0], "agent-blok")  # tryby agentów bez zmian

    def test_prohibition_of_further_agents(self) -> None:
        for narzedzie in ("Agent", "mcp__danaco-agents-mcp__danaco_agent_start", "mcp__danaco-agents-mcp__danaco_agent_send"):
            self.assertTrue(R.deny_nested_agents(narzedzie, {}, None), narzedzie)
            self.assertTrue(R.deny_subagent_tool(narzedzie), narzedzie)
        for polecenie in ("claude -p 'zrób'", "/danaco-kvm-gra2/danaco-services/danaco-code-cli/bin/danaco-official-engine-production --resume x",
                          "danaco-code-cli-launcher --profile danaco-official/subagent-general-agent -- -p x"):
            self.assertTrue(R.deny_nested_agents("Bash", {"command": polecenie}, polecenie), polecenie)
        self.assertIsNone(R.deny_subagent_tool("mcp__danaco-agents-mcp__danaco_agent_result"))

    def test_subagent_recognized_by_variable(self) -> None:
        stara = os.environ.pop("DANACO_SUBAGENT", None)
        try:
            self.assertFalse(H.is_subagent())
            os.environ["DANACO_SUBAGENT"] = "1"
            self.assertTrue(H.is_subagent())
            self.assertEqual(H.agent_notifications("dowolna"), "")
        finally:
            os.environ.pop("DANACO_SUBAGENT", None)
            if stara is not None:
                os.environ["DANACO_SUBAGENT"] = stara


class MockClock:
    """Podmiana modułu `time` w background_agents i state: czas płynie tylko na polecenie testu."""

    def __init__(self) -> None:
        self.t = 1_800_000_000.0

    def time(self) -> float:
        return self.t

    def __getattr__(self, nazwa):
        import time as prawdziwy
        return getattr(prawdziwy, nazwa)


@unittest.skip(REASON_RETIRED)
class StartBurstTests(unittest.TestCase):
    """Zabezpieczenie przed nagłym uruchomieniem wielu agentów: 10 startów na sesję w oknie 60 s, dalsze za zgodą Danaco Official."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.zegar = MockClock()
        self.stare = (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.time, S.time,
                      os.environ.get("DANACO_WORK_STATE"))
        A.base_dir = lambda konto=None: os.path.join(self.tmp.name, "agenci")
        A.system_account = lambda: "danaco-official"
        A.subagent_locks = lambda sesja: ("sleep", "test")
        A.wait_for_model_account = lambda sesja, nr, limit: A.load(sesja, nr)
        A.launch_runner = lambda katalog: os.getpid()
        A.time = S.time = self.zegar
        os.environ["DANACO_WORK_STATE"] = os.path.join(self.tmp.name, "stan")
        self.magazyn = S.Store()

    def tearDown(self) -> None:
        (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.time, S.time, stan) = self.stare
        if stan is None:
            os.environ.pop("DANACO_WORK_STATE", None)
        else:
            os.environ["DANACO_WORK_STATE"] = stan
        self.tmp.cleanup()

    def start(self, sesja: str = "sn1") -> dict:
        return A.launch(sesja, "ogolny", "zadanie")

    def starty(self, ile: int, sesja: str = "sn1") -> None:
        for _ in range(ile):
            self.start(sesja)

    def run_hook_command(self, tekst: str, sesja: str = "sn1") -> list[str]:
        pary, reszta = P.rozpoznaj(tekst)
        with self.magazyn.lock():
            stan = self.magazyn.load(sesja)
            _, _, dodatki = H.apply_commands(stan, sesja, pary, reszta)
            self.magazyn.save(stan, None)
        return dodatki["danaco_official"]

    def test_ten_in_window_pass_eleventh_rejected(self) -> None:
        konfig = A.load_config()
        self.assertEqual((konfig["limit_naraz"], konfig["okno_naraz_s"]), (10, 60))
        self.starty(10)
        with self.assertRaisesRegex(A.AgentError, r"10 agentów.*limit 10.*/zespol-zgoda-on"):
            self.start()
        self.assertEqual(len(A.session_agents("sn1")), 10)
        self.assertIn("AskUserQuestion", self.refusal_text())

    def refusal_text(self) -> str:
        try:
            self.start()
        except A.AgentError as blad:
            return str(blad)
        return ""

    def test_after_window_passes_again_window_is_sliding(self) -> None:
        for _ in range(5):
            self.start()
        self.zegar.t += 30
        self.starty(5)
        with self.assertRaises(A.AgentError):
            self.start()
        self.zegar.t += 31  # pierwsze 5 wypadło z okna (61 s), ostatnie 5 jeszcze w oknie (31 s)
        self.starty(5)
        with self.assertRaises(A.AgentError):
            self.start()
        self.zegar.t += 61
        self.start()

    def test_gradual_thirty_starts_at_intervals_pass(self) -> None:
        for _ in range(30):
            self.start()
            self.zegar.t += 61
        self.assertEqual(len(A.session_agents("sn1")), 30)

    def test_limit_applies_to_one_session(self) -> None:
        self.starty(10, "sn1")
        self.starty(10, "sn2")
        with self.assertRaises(A.AgentError):
            self.start("sn1")
        with self.assertRaises(A.AgentError):
            self.start("sn2")

    def test_consent_n_allows_n_more_and_is_consumed(self) -> None:
        self.starty(10)
        komunikat = self.run_hook_command("/zespol-zgoda-on 3")
        self.assertIn("jeszcze 3 agentów", komunikat[0])
        self.starty(3)
        with self.assertRaises(A.AgentError):
            self.start()
        self.assertEqual(len(A.session_agents("sn1")), 13)
        self.assertNotIn("zgoda", self.magazyn.load("sn1")["agenci"])

    def test_consent_expires_after_time(self) -> None:
        stara = A.load_config
        konfig = {**stara(), "okno_naraz_s": 600}  # okno dłuższe niż zgoda: wygaśnięcie nie wynika z opróżnienia okna
        A.load_config = lambda: konfig
        try:
            self.starty(10)
            self.run_hook_command("/zespol-zgoda-on 5 1")
            self.zegar.t += 59
            self.start()  # zgoda ważna (zostaje 4)
            self.zegar.t += 2  # 61 s od wydania
            with self.assertRaises(A.AgentError):
                self.start()
            self.assertNotIn("zgoda", self.magazyn.load("sn1")["agenci"])
        finally:
            A.load_config = stara

    def test_default_consent_time_is_15_minutes(self) -> None:
        self.run_hook_command("/zespol-zgoda-on 2")
        zgoda = self.magazyn.load("sn1")["agenci"]["zgoda"]
        self.assertEqual(zgoda["pozostalo"], 2)
        self.assertEqual(zgoda["do"], self.zegar.t + 15 * 60)

    def test_consent_off_revokes(self) -> None:
        self.starty(10)
        self.run_hook_command("/zespol-zgoda-on 5")
        self.assertIn("cofnięta", self.run_hook_command("/zespol-zgoda-on-off")[0])
        with self.assertRaises(A.AgentError):
            self.start()
        self.assertIn("Nie było zgody", self.run_hook_command("/zespol-zgoda-on-off")[0])

    def test_invalid_consent_use_changes_nothing(self) -> None:
        for zle in ("/zespol-zgoda-on", "/zespol-zgoda-on abc", "/zespol-zgoda-on 0", "/zespol-zgoda-on 5 0", "/zespol-zgoda-on 5 10 3", "/zespol-zgoda-on 5000"):
            self.assertIn("Użycie", self.run_hook_command(zle)[0], zle)
        self.assertNotIn("zgoda", self.magazyn.load("sn1")["agenci"])

    def test_consent_only_from_hook_command_not_from_agent_tools(self) -> None:
        self.starty(10)
        with self.assertRaises(A.AgentError):
            A.launch("sn1", "ogolny", "/zespol-zgoda-on 50")
        self.assertNotIn("zgoda", self.magazyn.load("sn1")["agenci"])
        with self.assertRaises(A.AgentError):
            self.start()

    def test_session_log_entries_on_refusal_and_consent_use(self) -> None:
        self.starty(10)
        with self.assertRaises(A.AgentError):
            self.start()
        self.run_hook_command("/zespol-zgoda-on 1")
        self.start()
        linie = "\n".join(S.log_tail(self.magazyn, "sn1", 50))
        self.assertIn("agenci-odmowa", linie)
        self.assertIn("agenci-zgoda-uzyta", linie)

    def test_password_unlock_gives_no_consent(self) -> None:
        self.starty(10)
        self.assertTrue(self.refusal_text())  # żadnego śladu zgody w stanie poza poleceniem /zespol-zgoda-on
        self.assertEqual(self.magazyn.load("sn1")["agenci"].get("zgoda"), None)

    def test_consent_commands_in_recognition_and_without_version_for_agents(self) -> None:
        self.assertEqual(P.rozpoznaj("/zespol-zgoda-on 4 10")[0], [("agent-zgoda", "4 10")])
        self.assertEqual(P.rozpoznaj("/zespol-zgoda-on-off")[0], [("agent-zgoda-off", "")])
        self.assertNotIn("agent-agent-zgoda", P.COMMANDS)
        self.assertEqual(P.for_subagents("/zespol-zgoda-on 2"), "/zespol-zgoda-on 2")


if __name__ == "__main__":
    unittest.main()
