# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy parametrów zespołu w `background_agents.py` (PA §A4.13, faza A8): role, effort, max_turns, budget_usd, write_scope, worktree.

Uruchomienie: python3 tests/test_team_agents.py. Stan agentów, sesji i hooka leży w katalogach tymczasowych; Code CLI nie jest
uruchamiany: runner zastępuje mock (proces, który pisze w swoim worktree i kończy commitem), a wiersz polecenia Danaco Code CLI i środowisko
procesu sprawdza podmieniony `AgentRun.run_process`. Dowód „3 agentów równolegle = 0 kolizji”: trzech wykonawców w rozłącznych
zakresach pracuje naraz, zbiory zapisanych ścieżek są rozłączne, a scalenie trzech gałęzi przechodzi bez konfliktu.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
REASON_RETIRED = "profile pomocnicze dawnego konta usunięte 17.10.2026 (decyzja Danaco Official: jedna konfiguracja na użytkownika); funkcja do przebudowy"
raise unittest.SkipTest(REASON_RETIRED)
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(MCP))
import mcp_environment  # noqa: E402

ROOT = Path(mcp_environment.config_root())  # repozytorium konfiguracji: DANACO_CONFIG_ROOT albo /<serwer>/danaco-config
HOOK_SCRIPTS = ROOT / "danaco-server-config" / "hooks" / "work-mode" / "scripts"
sys.path[:0] = [str(MCP), str(HOOK_SCRIPTS)]

import background_agents as A  # noqa: E402
import gateway_runner as KM  # noqa: E402

_STATE = "DANACO_WORK" "_STATE"
SESSION = "a8e5c0de-1111-2222-3333-444455556666"

#: Mock runnera: czeka na zapis pid przez `uruchom`, zapisuje plik w pierwszym katalogu `write_scope`, robi commit
#: w worktree, dopisuje ścieżkę do dziennika zapisów i kończy stanem „gotowy” z kosztem.
MOCK_RUNNER = r"""
import json, os, subprocess, sys, time

katalog, dziennik = sys.argv[1], sys.argv[2]
time.sleep(0.8)
dane = json.load(open(os.path.join(katalog, "agent.json"), encoding="utf-8"))
cel = dane["write_scope"][0]
start = time.time()
for i in range(3):
    sciezka = os.path.join(cel, f"wynik-{dane['nr']}-{i}.txt")
    with open(sciezka, "w", encoding="utf-8") as plik:
        plik.write(f"agent {dane['nr']} krok {i}\n")
    with open(dziennik, "a", encoding="utf-8") as plik:
        plik.write(json.dumps({"nr": dane["nr"], "path": os.path.realpath(sciezka), "t": time.time()}) + "\n")
    time.sleep(0.4)
if dane.get("worktree"):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", "add", "-A"], cwd=dane["worktree"]["path"], check=True, env=env)
    subprocess.run(["git", "commit", "-qm", f"wykonawca {dane['nr']}"], cwd=dane["worktree"]["path"], check=True, env=env)
dane.update(stan="gotowy", koniec=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), wynik="gotowe", koszt_usd=0.5,
            koszt_laczny_usd=0.5, tur=1, praca_od=start, praca_do=time.time())
tmp = os.path.join(katalog, "agent.json.mock")
json.dump(dane, open(tmp, "w", encoding="utf-8"))
os.replace(tmp, os.path.join(katalog, "agent.json"))
"""


def git(*argumenty: str, cwd: str) -> str:
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
               LC_ALL="C")
    return subprocess.run(["git", *argumenty], cwd=cwd, check=True, capture_output=True, text=True, env=env).stdout.strip()


class BaseCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="a8-zespol-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.zachowane = {n: getattr(A, n) for n in ("base_dir", "system_account", "launch_runner", "temp_dir")}
        self.addCleanup(lambda: [setattr(A, n, f) for n, f in self.zachowane.items()])
        for zmienna in ("DANACO_SESSION", "DANACO_WRITE_SCOPE", "DANACO_MODEL_ACCOUNT"):
            if zmienna in os.environ:
                stara = os.environ.pop(zmienna)
                self.addCleanup(os.environ.__setitem__, zmienna, stara)
        for zmienna, wartosc in ((_STATE, os.path.join(self.tmp, "stan")), ("DANACO_SESSIONS_ROOT", os.path.join(self.tmp, "sesje")),
                                 ("DANACO_MODEL_ACCOUNT", "konto-test")):
            stara = os.environ.get(zmienna)
            os.environ[zmienna] = wartosc
            self.addCleanup(lambda z=zmienna, s=stara: os.environ.pop(z, None) if s is None else os.environ.__setitem__(z, s))
        os.makedirs(os.path.join(self.tmp, "stan"))
        self.sesja_kat = os.path.join(self.tmp, "sesje", "danaco-official", f"2026-10-14-{SESSION[:8]}")
        os.makedirs(os.path.join(self.sesja_kat, "work"))
        A.base_dir = lambda konto=None: os.path.join(self.tmp, "agenci")
        A.system_account = lambda: "danaco-official"
        A.temp_dir = lambda: os.path.join(self.tmp, "tmpdir")
        os.makedirs(os.path.join(self.tmp, "tmpdir"))
        self.dziennik_zapisow = os.path.join(self.tmp, "zapisy.jsonl")
        self.mock_script = os.path.join(self.tmp, "mock.py")
        Path(self.mock_script).write_text(MOCK_RUNNER, encoding="utf-8")
        self.procesy: list[subprocess.Popen] = []
        self.addCleanup(lambda: [p.wait(timeout=30) for p in self.procesy])
        A.launch_runner = self.mock_runner
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        git("init", "-q", "-b", "main", cwd=self.repo)
        for katalog in ("modul-a", "modul-b", "modul-c"):
            os.makedirs(os.path.join(self.repo, katalog))
            Path(self.repo, katalog, "README.md").write_text(f"# {katalog}\n", encoding="utf-8")
        git("add", "-A", cwd=self.repo)
        git("commit", "-qm", "start", cwd=self.repo)

    def mock_runner(self, katalog: str) -> int:
        proces = subprocess.Popen([sys.executable, "-I", self.mock_script, katalog, self.dziennik_zapisow], start_new_session=True)
        self.procesy.append(proces)
        return proces.pid

    def without_runner(self, katalog: str) -> int:
        return os.getpid()


class ParametersTests(BaseCase):
    def test_role_fills_type_model_effort_turns_budget_and_scope(self) -> None:
        A.launch_runner = self.without_runner
        dane = A.launch(SESSION, "", "zbadaj moduł a", role="badacz", katalog_roboczy=self.repo, czekaj_s=0)
        self.assertEqual((dane["typ"], dane["rola"], dane["rola_nazwa"]), ("rozpoznanie", "researcher", "badacz"))
        self.assertEqual(dane["model"], A.full_model(A.load_config(), "sonnet-5-5"))
        self.assertEqual((dane["effort"], dane["max_turns"], dane["budget_usd"]), ("low", 40, 4.0))
        self.assertTrue(dane["write_scope"][0].startswith(os.path.join(self.sesja_kat, "work", "team", "badacz-")))
        self.assertTrue(os.path.isdir(dane["write_scope"][0]))
        self.assertIsNone(dane["worktree"])

    def test_controller_on_forced_model_and_coordinator_rejected(self) -> None:
        A.launch_runner = self.without_runner
        dane = A.launch(SESSION, "", "sprawdź wynik", role="controller", katalog_roboczy=self.repo, czekaj_s=0)
        self.assertEqual((dane["typ"], A.short_model(dane["model"])), ("weryfikator", "opus-5-5"))
        with self.assertRaises(A.AgentError) as blad:
            A.launch(SESSION, "", "x", role="koordynator", katalog_roboczy=self.repo, czekaj_s=0)
        self.assertIn("sesja główna", str(blad.exception))
        with self.assertRaises(A.AgentError):
            A.launch(SESSION, "", "x", role="nieznana", czekaj_s=0)

    def test_explicit_parameters_and_validation(self) -> None:
        A.launch_runner = self.without_runner
        dane = A.launch(SESSION, "ogolny", "zadanie", effort="high", max_turns=7, budget_usd=1.5, katalog_roboczy=self.repo, czekaj_s=0)
        self.assertEqual((dane["effort"], dane["max_turns"], dane["budget_usd"], dane["rola"]), ("high", 7, 1.5, ""))
        for parametry, tekst in (({"effort": "turbo"}, "effort"), ({"max_turns": 5000}, "max_turns"),
                                 ({"budget_usd": -1}, "budget_usd"), ({"write_scope": ["/"]}, "zbyt ogólna")):
            with self.assertRaises(A.AgentError) as blad:
                A.launch(SESSION, "ogolny", "zadanie", katalog_roboczy=self.repo, czekaj_s=0, **parametry)
            self.assertIn(tekst, str(blad.exception))

    def test_old_call_without_parameters_works_as_before(self) -> None:
        A.launch_runner = self.without_runner
        dane = A.launch(SESSION, "rozpoznanie", "zadanie", katalog_roboczy=self.repo, czekaj_s=0)
        self.assertEqual((dane["rola"], dane["write_scope"], dane["worktree"], dane["effort"], dane["budget_usd"]), ("", [], None, "", 0.0))
        self.assertEqual(A.team_command_line(["cli", "--model", "m"], dane), ["cli", "--model", "m"])

    def test_schema_of_agent_run_tool(self) -> None:
        wejscie = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
        wynik = subprocess.run([sys.executable, str(MCP / "danaco-agents-mcp.py")], input=wejscie, capture_output=True, text=True,
                               env={"PATH": os.environ["PATH"]}, check=True)
        narzedzie = next(t for t in json.loads(wynik.stdout)["result"]["tools"] if t["name"] == "danaco_agent_start")
        wlasciwosci = narzedzie["inputSchema"]["properties"]
        for klucz in ("role", "effort", "max_turns", "budget_usd", "write_scope", "worktree"):
            self.assertIn(klucz, wlasciwosci)
        self.assertEqual(narzedzie["inputSchema"]["required"], ["task"])
        self.assertEqual(wlasciwosci["write_scope"]["type"], "array")


class LimitsTests(BaseCase):
    def test_overlapping_scopes_rejected_disjoint_accepted(self) -> None:
        A.launch_runner = self.without_runner
        a = os.path.join(self.repo, "modul-a")
        A.launch(SESSION, "wykonawca", "a", write_scope=[a], katalog_roboczy=self.repo, czekaj_s=0)
        for kolizyjny in ([a], [os.path.join(a, "pod")], [self.repo]):
            with self.assertRaises(A.AgentError) as blad:
                A.launch(SESSION, "wykonawca", "b", write_scope=kolizyjny, katalog_roboczy=self.repo, czekaj_s=0)
            self.assertIn("nakłada się", str(blad.exception))
        dane = A.launch(SESSION, "wykonawca", "b", write_scope=["modul-a-obok", "modul-b"], katalog_roboczy=self.repo, czekaj_s=0)
        self.assertIn(os.path.join(self.repo, "modul-b"), dane["write_scope"])

    def test_scope_of_finished_agent_does_not_block(self) -> None:
        A.launch_runner = self.without_runner
        a = os.path.join(self.repo, "modul-a")
        dane = A.launch(SESSION, "wykonawca", "a", write_scope=[a], katalog_roboczy=self.repo, czekaj_s=0)
        sciezka = os.path.join(A.agent_dir(SESSION, dane["nr"]), "agent.json")
        A.write_json(sciezka, dict(A.read_json(sciezka), stan="gotowy", koniec=A.teraz()))
        A.launch(SESSION, "wykonawca", "a2", write_scope=[a], katalog_roboczy=self.repo, czekaj_s=0)

    def test_team_budget_30_usd_from_role(self) -> None:
        A.launch_runner = self.without_runner
        for katalog in ("modul-a", "modul-b", "modul-c"):
            A.launch(SESSION, "", katalog, role="wykonawca", write_scope=[katalog], worktree=False, katalog_roboczy=self.repo, czekaj_s=0)
        with self.assertRaises(A.AgentError) as blad:  # 3 × 8 = 24, kontroler 10 → 34 > 30
            A.launch(SESSION, "", "kontrola", role="kontroler", katalog_roboczy=self.repo, czekaj_s=0)
        self.assertIn("budżet zespołu 30", str(blad.exception))
        A.launch(SESSION, "", "kontrola", role="kontroler", budget_usd=6, katalog_roboczy=self.repo, czekaj_s=0)

    def test_team_budget_from_team_json(self) -> None:
        A.launch_runner = self.without_runner
        Path(self.sesja_kat, "zespol.json").write_text(json.dumps({"version": 1, "budget_usd": 5}), encoding="utf-8")
        with self.assertRaises(A.AgentError):
            A.launch(SESSION, "", "x", role="wykonawca", worktree=False, katalog_roboczy=self.repo, czekaj_s=0)

    def test_total_limit_and_burst_limit_from_agents_json(self) -> None:
        A.launch_runner = self.without_runner
        konfig = A.load_config()
        self.assertEqual((konfig["limit_jednoczesnych"], konfig["limit_naraz"]), (1000, 10))
        stara = A.load_config
        self.addCleanup(setattr, A, "load_config", stara)
        A.load_config = lambda: dict(stara(), limit_jednoczesnych=2)
        A.launch(SESSION, "", "1", role="badacz", czekaj_s=0)
        A.launch(SESSION, "", "2", role="badacz", czekaj_s=0)
        with self.assertRaises(A.AgentError) as blad:
            A.launch(SESSION, "", "3", role="badacz", czekaj_s=0)
        self.assertIn("Limit 2", str(blad.exception))
        A.load_config = lambda: dict(stara(), limit_naraz=2)
        with self.assertRaises(A.AgentError) as blad:
            A.launch(SESSION, "", "3", role="badacz", czekaj_s=0)
        self.assertIn("/zespol-zgoda-on", str(blad.exception))

    def test_cli_flags_and_budget_after_resume(self) -> None:
        dane = {"effort": "low", "max_turns": 40, "budget_usd": 4, "koszt_laczny_usd": 1.25}
        wiersz = A.team_command_line(["cli", "--effort", "medium", "--print"], dane)
        self.assertEqual(wiersz, ["cli", "--effort", "low", "--print", "--max-turns", "40", "--max-budget-usd", "2.75"])

    def test_exhausted_budget_stops_before_resume(self) -> None:
        A.launch_runner = self.without_runner
        dane = A.launch(SESSION, "", "x", role="badacz", czekaj_s=0)
        katalog = A.agent_dir(SESSION, dane["nr"])
        A.write_json(os.path.join(katalog, "agent.json"), dict(A.read_json(os.path.join(katalog, "agent.json")),
                                                                koszt_laczny_usd=4.2, pid_runnera=None))
        przebieg = A.AgentRun(katalog, A.read_json(os.path.join(katalog, "agent.json")), A.load_config())
        self.assertTrue(A.budget_exhausted(przebieg))
        stan = A.read_json(os.path.join(katalog, "agent.json"))
        self.assertEqual((stan["stan"], stan["powod_zatrzymania"]), ("zatrzymany", "budżet"))


class RunnerTests(BaseCase):
    def test_runner_passes_flags_and_DANACO_WRITE_SCOPE(self) -> None:
        A.launch_runner = self.without_runner
        dane = A.launch(SESSION, "", "x", role="wykonawca", write_scope=["modul-a"], katalog_roboczy=self.repo, czekaj_s=0)
        katalog = A.agent_dir(SESSION, dane["nr"])
        przechwycone: dict = {}
        zachowane = (KM.profile_command, KM.launcher_environment, A.AgentRun.run_process)
        self.addCleanup(lambda: [setattr(KM, "profile_command", zachowane[0]), setattr(KM, "launcher_environment", zachowane[1]),
                                 setattr(A.AgentRun, "run_process", zachowane[2])])

        def profile_command(profile, config, model, arguments=(), *, background_environment=None, **_):
            przechwycone["profil"], przechwycone["tlo"] = profile, dict(background_environment or {})
            return ["launcher", "--profile", profile, "--", "--model", model, *arguments]

        KM.profile_command = profile_command
        KM.launcher_environment = lambda: {"PATH": "/usr/bin"}

        def mock_run(przebieg, wiersz, srodowisko):
            przechwycone.update(wiersz=wiersz, srodowisko=srodowisko)
            skrzynka = os.path.join(przebieg.katalog, "skrzynka")
            for nazwa in os.listdir(skrzynka):
                if nazwa.endswith(".json"):
                    os.replace(os.path.join(skrzynka, nazwa), os.path.join(skrzynka, nazwa[:-5] + ".odebrane"))
            przebieg.bylo_wynik = True
            return 0, ""

        A.AgentRun.run_process = mock_run
        self.assertEqual(A.runner(katalog), 0)
        wiersz = przechwycone["wiersz"]
        self.assertEqual(wiersz[wiersz.index("--effort") + 1], "medium")
        self.assertEqual(wiersz[wiersz.index("--max-turns") + 1], "120")
        self.assertEqual(wiersz[wiersz.index("--max-budget-usd") + 1], "8.00")
        self.assertEqual(wiersz[:3], ["launcher", "--profile", przechwycone["profil"]])
        self.assertEqual(przechwycone["srodowisko"], {"PATH": "/usr/bin"})
        self.assertEqual(przechwycone["tlo"]["DANACO_SUBAGENT"], "1")
        zakres = json.loads(przechwycone["tlo"]["DANACO_WRITE_SCOPE"])
        self.assertEqual(zakres, dane["write_scope"])
        # przydzielony katalog repozytorium wskazuje odpowiednik w worktree agenta, nie repozytorium główne
        self.assertIn(os.path.join(dane["worktree"]["path"], "modul-a"), zakres)
        self.assertNotIn(os.path.join(self.repo, "modul-a"), zakres)
        self.assertEqual(dane["write_scope_logical"], [os.path.join(self.repo, "modul-a")])


class WorktreeTests(BaseCase):
    def test_worktree_on_separate_branch_in_tmpdir(self) -> None:
        A.launch_runner = self.without_runner
        dane = A.launch(SESSION, "", "x", role="wykonawca", katalog_roboczy=self.repo, czekaj_s=0)
        drzewo = dane["worktree"]
        self.assertTrue(drzewo["path"].startswith(os.path.join(self.tmp, "tmpdir", f"zespol-{SESSION[:8]}")))
        self.assertEqual(drzewo["branch"], f"zespol/{SESSION[:8]}-{dane['nr']:03d}-wykonawca")
        self.assertEqual(dane["katalog_roboczy"], drzewo["path"])
        self.assertEqual(git("rev-parse", "--abbrev-ref", "HEAD", cwd=drzewo["path"]), drzewo["branch"])
        self.assertEqual(drzewo["base"], git("rev-parse", "HEAD", cwd=self.repo))
        self.assertIn(drzewo["path"], git("worktree", "list", cwd=self.repo))

    def test_worktree_outside_repository_is_refusal(self) -> None:
        A.launch_runner = self.without_runner
        poza = os.path.join(self.tmp, "poza")
        os.makedirs(poza)
        with self.assertRaises(A.AgentError) as blad:
            A.launch(SESSION, "", "x", role="wykonawca", katalog_roboczy=poza, czekaj_s=0)
        self.assertIn("worktree wymaga repozytorium git", str(blad.exception))
        self.assertEqual(A.numery(SESSION), [])


class ThreeExecutorsTests(BaseCase):
    def test_three_executors_in_parallel_zero_collisions_and_merge_without_conflict(self) -> None:
        agenci = [A.launch(SESSION, "", f"zmiany w {k}", role="wykonawca", write_scope=[k], katalog_roboczy=self.repo, czekaj_s=0)
                  for k in ("modul-a", "modul-b", "modul-c")]
        with self.assertRaises(A.AgentError):  # czwarty w zakresie pracującego wykonawcy: odmowa przed startem
            A.launch(SESSION, "", "kolizja", role="wykonawca", write_scope=["modul-b/pod"], katalog_roboczy=self.repo, czekaj_s=0)
        koniec = time.time() + 60
        while time.time() < koniec and any(A.load(SESSION, a["nr"])["stan"] != "gotowy" for a in agenci):
            time.sleep(0.3)
        stany = [A.load(SESSION, a["nr"]) for a in agenci]
        self.assertEqual([s["stan"] for s in stany], ["gotowy"] * 3)
        # (a) praca jednoczesna: przedziały zapisu wszystkich trzech mają część wspólną
        self.assertLess(max(s["praca_od"] for s in stany), min(s["praca_do"] for s in stany))
        # (b) zbiory ścieżek zapisu rozłączne, każda w zakresie swojego agenta
        zapisy: dict[int, set[str]] = {}
        for wiersz in Path(self.dziennik_zapisow).read_text(encoding="utf-8").splitlines():
            wpis = json.loads(wiersz)
            zapisy.setdefault(wpis["nr"], set()).add(wpis["path"])
        self.assertEqual(len(zapisy), 3)
        wszystkie = [p for zbior in zapisy.values() for p in zbior]
        self.assertEqual(len(wszystkie), len(set(wszystkie)), "kolizja zapisu")
        for s in stany:
            self.assertTrue(all(any(A.overlap(p, z) for z in s["write_scope"]) for p in zapisy[s["nr"]]))
        # (c) scalenie gałęzi worktree bez konfliktu
        for s in stany:
            git("merge", "--no-commit", "--no-ff", s["worktree"]["branch"], cwd=self.repo)
            git("commit", "-qm", f"scalenie {s['nr']}", cwd=self.repo)
        self.assertEqual(git("status", "--porcelain", cwd=self.repo), "")
        self.assertEqual(len(git("ls-files", cwd=self.repo).splitlines()), 3 + 9)
        # (d) koszt każdej roli ≤ jej budżet
        self.assertTrue(all(A.agent_cost(s) <= s["budget_usd"] for s in stany))


if __name__ == "__main__":
    unittest.main()
