#!/usr/bin/env python3
"""Accessible product repos: sibling patches still apply. python3 scripts/test_sibling_patches.py

Constructor pin `bfc7d3b` has its own test.yml and ci.yml, but neither runs tests/compiler.test.cjs. This gate clones the pin, applies
docs/patches/constructor-core-strict-ir.patch (strict mode in core/constructor.js, the one compiler)
then constructor-engine-core.patch (engine.js and app.js call it) then
constructor-compiler-tests.patch (tests/compiler.test.cjs and a test.yml step), and runs
node --test tests/compiler.test.cjs (62 passed) and the repo's own
node --test tests/*.test.js tests/unit/*.test.js (fail 0). It also asserts no file the
constructor repo wrote under tests/ is changed. Extra `constructor-ir-4896ddd.patch` /
`constructor-inspect-4896ddd.patch` are a thinner alternate stack (do not mix
with the 3). Portable Python IR is `scripts/constructor_ir.py`.
OpenVault patches apply on pin `3ba51cd` then `uv run pytest` on the routing+chat+crew-gate+ship-claim+free-pool files (>= 90 passed). The 28th patch (`openvault-crew-netie.patch`) makes `/api/crew/gate` call `from netie.crew import refuse_crew_gate` when Netie is installed. Then `openvault-crew-skill-ids.patch` lets kind=skill through when the POST carries ids-only `skill_ids`. Then `openvault-free-pool.patch` + `openvault-free-pool-route.patch` add `POST /api/route/free`. Then `openvault-ship-claim-ov.patch` forwards `ov=` from `claim_deploy` / the live engine label / `/api/ship/engine` (in-process crew post, no HTTP loopback). HT1 is still not done.
Cortex `cortex-netie-path.patch` applies on pin `304bf84` (do not uv-add Netie.git). `cortex-web-via-runner.patch` applies on that pin (`default_broker` no web/discovery skip). `cortex-role-execute.patch` applies after those (`require_role` on execute modules). `cortex-observe-guard.patch` applies after those (`computer.observe` through guard_observe). dms `dms-netie-acl.patch` applies on pin `ebe65cc` (`live_ask` / browse through `netie.dms` when installed). Pointer `pointer-netie-hands.patch` then `pointer-observe-guard.patch` apply on pin `b42b98d` (UACC search drops planner/clipboard/window dump; native observe stays DR-0005; governed:true is opt-in). Control `control-netie-board.patch` applies on pin `93959c6` (`guard_issue_board` / Guacamole 405s). Netie-KB `kb-netie-index.patch` applies on pin `10356e5` when the clone is readable (skill `kb_show` is ids-only). The repo is private: GitHub docs-ci clones with `NETIE_KB_DEPLOY_KEY` and fails without it (#91). Local `make ci` skipTests that clone instead. Founder apply-all: `scripts/apply_product_patches.py` clones the same pins (does not push).
"""

from __future__ import annotations

import os
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apply_product_patches import CONSTRUCTOR_STACK, SIBLING_PINS, _clone_pinned

ROOT = Path(__file__).resolve().parents[1]
PATCHES = ROOT / "docs" / "patches"
_LOCAL_BIN = str(Path.home() / ".local" / "bin")
os.environ["PATH"] = _LOCAL_BIN + os.pathsep + os.environ.get("PATH", "")


def kb_clone_denied(blob: str) -> bool:
    """True when git could not read private Netie-KB (no token), not a pin miss."""
    text = blob.lower()
    return any(
        needle in text
        for needle in (
            "could not read username",
            "authentication failed",
            "repository not found",
            "could not read password",
            "access denied",
        )
    )


def kb_auth_skip_allowed() -> bool:
    """Local make ci may skip; GitHub docs-ci must fail (#91)."""
    return not os.environ.get("GITHUB_ACTIONS")


def _run(
    cmd: list[str],
    cwd: Path | None = None,
    *,
    timeout: int = 120,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


class SiblingPatchTests(unittest.TestCase):
    def test_kb_clone_denied_names_auth(self) -> None:
        self.assertTrue(
            kb_clone_denied(
                "fatal: could not read Username for 'https://github.com': "
                "No such device or address"
            )
        )
        self.assertTrue(kb_clone_denied("Authentication failed for Netie-KB"))
        self.assertTrue(kb_clone_denied("ERROR: Repository not found."))
        self.assertFalse(kb_clone_denied("fatal: couldn't find remote ref 10356e5"))
        self.assertFalse(kb_clone_denied(""))

    def test_kb_auth_skip_is_local_only(self) -> None:
        with unittest.mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            self.assertFalse(kb_auth_skip_allowed())
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"}
        with unittest.mock.patch.dict(os.environ, env, clear=True):
            self.assertTrue(kb_auth_skip_allowed())

    def test_constructor_compiler_tests_on_patched_head(self) -> None:
        patches = [PATCHES / name for name in CONSTRUCTOR_STACK]
        self.assertTrue(all(patch.is_file() for patch in patches))
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "constructor"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/constructor.git",
                dest,
                SIBLING_PINS["constructor"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            # Tests the constructor repo wrote: every file under tests/ at the pin.
            listed = _run(
                ["git", "ls-tree", "-r", "--name-only", "HEAD", "tests/"], cwd=dest
            )
            self.assertEqual(listed.returncode, 0, listed.stderr)
            sibling_tests = set(listed.stdout.split())
            self.assertIn("tests/pages-honesty.test.js", sibling_tests)
            for patch in patches:
                applied = _run(["git", "apply", str(patch)], cwd=dest)
                self.assertEqual(applied.returncode, 0, applied.stderr)
            changed = _run(["git", "diff", "--name-only", "HEAD"], cwd=dest)
            self.assertEqual(changed.returncode, 0, changed.stderr)
            touched = sibling_tests.intersection(changed.stdout.split())
            self.assertEqual(
                touched, set(), "a patch edits a test the constructor repo wrote"
            )
            tests = _run(["node", "--test", "tests/compiler.test.cjs"], cwd=dest)
            self.assertEqual(tests.returncode, 0, tests.stdout + tests.stderr)
            self.assertIn("pass 62", tests.stdout + tests.stderr)
            own = _run(
                ["sh", "-c", "node --test tests/*.test.js tests/unit/*.test.js"],
                cwd=dest,
                timeout=300,
            )
            self.assertEqual(own.returncode, 0, own.stdout + own.stderr)
            self.assertIn("fail 0", own.stdout + own.stderr)
            # One compiler: the strict checks live in core, not in engine.js.
            core = (dest / "core" / "constructor.js").read_text(encoding="utf-8")
            engine = (dest / "engine.js").read_text(encoding="utf-8")
            self.assertIn(
                'WRITE_ACTIONS = ["export_pptx", "item.intake", "amend.apply", "call_action"]',
                core,
            )
            self.assertIn("NOTE_LEAK", core)
            self.assertIn("function cortexPayload", core)
            self.assertIn("nodes: ir.nodes", core)
            self.assertIn("compiledById", core)
            self.assertIn("function applyObjectType", core)
            for moved in (
                "WRITE_ACTIONS",
                "NOTE_LEAK",
                "compiledById",
                "function applyObjectType",
                "function cortexPayload",
                "function compileStrict",
            ):
                self.assertNotIn(moved, engine)
            self.assertIn("Core.compileIR(canvasState(state), { strict: true })", engine)
            self.assertIn("Core.cortexPayload(canvasState", engine)
            self.assertIn("function bindWhenReady", engine)
            app = (dest / "app.js").read_text(encoding="utf-8")
            self.assertNotIn("Object.keys(OBJECTS[value].points)[0]", app)
            self.assertIn("applyObjectType(node, value, OBJECTS)", app)
            html = (dest / "index.html").read_text(encoding="utf-8")
            core_at = html.find("core/constructor.js")
            app_at = html.find("app.js")
            engine_at = html.find("engine.js")
            self.assertGreater(core_at, -1)
            self.assertGreater(app_at, core_at)
            self.assertGreater(engine_at, app_at)

    def test_openvault_patches_apply_on_main(self) -> None:
        detect = PATCHES / "openvault-detect-stacks.patch"
        strict = PATCHES / "openvault-strict-random.patch"
        lkgp = PATCHES / "openvault-lkgp.patch"
        self.assertTrue(detect.is_file() and strict.is_file() and lkgp.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "OpenVault"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/OpenVault.git",
                dest,
                SIBLING_PINS["openvault"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            # lkgp must follow strict-random (both edit StrategyName).
            # crew-gate is independent of routing files.
            crew = PATCHES / "openvault-crew-gate.patch"
            ctx = PATCHES / "openvault-context-headroom.patch"
            reset = PATCHES / "openvault-reset-window.patch"
            aware = PATCHES / "openvault-reset-aware.patch"
            cache = PATCHES / "openvault-cache-optimized.patch"
            shapes = PATCHES / "openvault-execution-shapes.patch"
            chat = PATCHES / "openvault-chat-dispatch.patch"
            hop = PATCHES / "openvault-hop-walk.patch"
            failover = PATCHES / "openvault-hop-failover.patch"
            park = PATCHES / "openvault-hop-park.patch"
            stream = PATCHES / "openvault-hop-stream.patch"
            relay = PATCHES / "openvault-hop-relay.patch"
            trace = PATCHES / "openvault-hop-trace.patch"
            usage = PATCHES / "openvault-hop-usage.patch"
            persist = PATCHES / "openvault-hop-persist.patch"
            anth = PATCHES / "openvault-hop-anthropic.patch"
            scope = PATCHES / "openvault-hop-scope.patch"
            serve = PATCHES / "openvault-hop-serve.patch"
            bound = PATCHES / "openvault-hop-bound.patch"
            catalog = PATCHES / "openvault-hop-catalog.patch"
            quota = PATCHES / "openvault-quota-share.patch"
            strip = PATCHES / "openvault-hop-strip.patch"
            sidecar = PATCHES / "openvault-hop-sidecar.patch"
            ship = PATCHES / "openvault-ship-netie.patch"
            crew_netie = PATCHES / "openvault-crew-netie.patch"
            crew_ids = PATCHES / "openvault-crew-skill-ids.patch"
            free_pool = PATCHES / "openvault-free-pool.patch"
            free_route = PATCHES / "openvault-free-pool-route.patch"
            ship_ov = PATCHES / "openvault-ship-claim-ov.patch"
            self.assertTrue(
                crew.is_file()
                and ctx.is_file()
                and reset.is_file()
                and aware.is_file()
                and cache.is_file()
                and shapes.is_file()
                and chat.is_file()
                and hop.is_file()
                and failover.is_file()
                and park.is_file()
                and stream.is_file()
                and relay.is_file()
                and trace.is_file()
                and usage.is_file()
                and persist.is_file()
                and anth.is_file()
                and scope.is_file()
                and serve.is_file()
                and bound.is_file()
                and catalog.is_file()
                and quota.is_file()
                and strip.is_file()
                and sidecar.is_file()
                and ship.is_file()
                and crew_netie.is_file()
                and crew_ids.is_file()
                and free_pool.is_file()
                and free_route.is_file()
                and ship_ov.is_file()
            )
            for patch in (
                detect,
                strict,
                lkgp,
                crew,
                ctx,
                reset,
                aware,
                cache,
                shapes,
                chat,
                hop,
                failover,
                park,
                stream,
                relay,
                trace,
                usage,
                persist,
                anth,
                scope,
                serve,
                bound,
                catalog,
                quota,
                strip,
                sidecar,
                ship,
                crew_netie,
                crew_ids,
                free_pool,
                free_route,
                ship_ov,
            ):
                check = _run(["git", "apply", "--check", str(patch)], cwd=dest)
                self.assertEqual(check.returncode, 0, f"{patch.name}: {check.stderr}")
                applied = _run(["git", "apply", str(patch)], cwd=dest)
                self.assertEqual(applied.returncode, 0, f"{patch.name}: {applied.stderr}")
            # Rule 1 of DR-PROPOSED-parked-patches-yield-to-sibling-tests: the stack
            # may add test files under any tests dir but must not edit, delete or
            # rename one OpenVault wrote. `add -N` makes new files show as "A".
            intent = _run(["git", "add", "-N", "."], cwd=dest)
            self.assertEqual(intent.returncode, 0, intent.stderr)
            changed = _run(
                [
                    "git",
                    "diff",
                    "--name-status",
                    SIBLING_PINS["openvault"],
                    "--",
                    ":(glob)**/tests/**",
                    ":(glob)**/test_*.py",
                ],
                cwd=dest,
            )
            self.assertEqual(changed.returncode, 0, changed.stderr)
            not_added = [
                line for line in changed.stdout.splitlines() if not line.startswith("A\t")
            ]
            self.assertEqual(
                not_added, [], "stack edits an OpenVault test file: " + repr(not_added)
            )
            self.assertIn("A\tOpenMW/tests/test_route_strategies_netie.py", changed.stdout)
            strategies = (
                dest / "OpenMW" / "openmw" / "openvault" / "route" / "strategies.py"
            ).read_text(encoding="utf-8")
            self.assertIn('if strategy == "lkgp":', strategies)
            self.assertIn('if strategy == "context-optimized":', strategies)
            self.assertIn('if strategy == "headroom":', strategies)
            self.assertIn('if strategy == "reset-window":', strategies)
            self.assertIn('if strategy == "reset-aware":', strategies)
            self.assertIn('if strategy == "cache-optimized":', strategies)
            self.assertIn("StrategyNotASort", strategies)
            execution = (
                dest / "OpenMW" / "openmw" / "openvault" / "route" / "execution.py"
            ).read_text(encoding="utf-8")
            self.assertIn("def plan_fusion", execution)
            self.assertIn("def run_pipeline", execution)
            self.assertIn("def resolve_auto", execution)
            self.assertIn("def dispatch_combo", execution)
            self.assertIn("def chat_shape_refusal", execution)
            self.assertIn("def hop_call_model", execution)
            self.assertIn("def pick_hop", execution)
            self.assertIn("def hops_for_model", execution)
            proxy = (
                dest / "OpenMW" / "openmw" / "openvault" / "vault" / "proxy.py"
            ).read_text(encoding="utf-8")
            self.assertIn("chat_shape_refusal", proxy)
            self.assertIn("_run_execution_shape", proxy)
            self.assertIn("Execution-shape posts use the same classify_attempt", proxy)
            self.assertIn("sse_wrap_text", execution)
            self.assertIn("def relay_available_from_body", execution)
            self.assertIn("Last hop may SSE", proxy)
            self.assertIn("relay_handoff_from_body", proxy)
            self.assertIn("Last successful hop, not", proxy)
            self.assertIn("Last hop usage only", proxy)
            self.assertIn("remember_relay_handoff", execution)
            self.assertIn("resolve_relay_handoff", proxy)
            self.assertIn("In-process caller handoff store", proxy)
            self.assertIn("anthropic chat not via /v1 proxy yet", execution)
            self.assertIn("scoped by tenant", proxy)
            self.assertIn("no hop can serve model", execution)
            self.assertIn("MAX_RELAY_PER_SCOPE", execution)
            self.assertIn("def hop_serves_listed", execution)
            self.assertIn("Catalog membership, not resolve_model", proxy)
            self.assertIn("quota-share is OmniRoute-internal", execution)
            self.assertIn("parallel quorum-grace not ported", execution)
            self.assertIn("unported_http", proxy)
            budget = (
                dest / "OpenMW" / "openmw" / "openvault" / "vault" / "budget.py"
            ).read_text(encoding="utf-8")
            self.assertIn("def hop_body_from_chat", execution)
            self.assertIn("CREW_SIDECARS", execution)
            self.assertIn("crew_body_http", proxy)
            self.assertIn("hop_body_from_chat", budget)
            app_py = (dest / "OpenMW" / "openmw" / "openvault" / "app.py").read_text(
                encoding="utf-8"
            )
            self.assertIn('"/api/crew/gate"', app_py)
            self.assertIn('"/api/route/free"', app_py)
            self.assertIn("from openmw.openvault.crew_netie import check_crew_gate", app_py)
            crew_mod = (
                dest / "OpenMW" / "openmw" / "openvault" / "crew_netie.py"
            ).read_text(encoding="utf-8")
            self.assertIn("from netie.crew import refuse_crew_gate", crew_mod)
            self.assertIn("def check_crew_gate", crew_mod)
            self.assertIn("skill_ids", crew_mod)
            free_mod = (
                dest / "OpenMW" / "openmw" / "openvault" / "route" / "free_pool.py"
            ).read_text(encoding="utf-8")
            self.assertIn("from netie.route import assist_free_pool", free_mod)
            self.assertIn("def pick_free_pool", free_mod)
            claim = (
                dest / "OpenMW" / "openmw" / "openvault" / "ship" / "netie_claim.py"
            ).read_text(encoding="utf-8")
            self.assertIn("from netie.route import report_deploy", claim)
            self.assertIn("def claim_deploy", claim)
            self.assertIn("def bind_claim_ov", claim)
            self.assertIn("inspect.signature", claim)
            self.assertIn("parent_run_id", claim)
            engine = (
                dest / "OpenMW" / "openmw" / "openvault" / "ship" / "engine.py"
            ).read_text(encoding="utf-8")
            self.assertIn("claim_deploy", engine)
            self.assertIn("parent_run_id", engine)
            self.assertIn("bind_claim_ov", app_py)
            if shutil.which("uv") is None:
                self.fail("uv required to run OpenVault routing tests")
            routed = _run(
                [
                    "uv",
                    "run",
                    "--with-editable",
                    str(ROOT),
                    "pytest",
                    "tests/test_route_strategies.py",
                    "tests/test_route_strategies_netie.py",
                    "tests/test_detect_stacks_tmp_path.py",
                    "tests/test_execution_shapes.py",
                    "tests/test_execution_chat.py",
                    "tests/test_freeroute_acceptance.py",
                    "tests/test_freeroute_metering.py",
                    "tests/test_freeroute_metering_strip.py",
                    "tests/test_crew_gate.py",
                    "tests/test_crew_netie_gate.py",
                    "tests/test_ship_netie_claim.py",
                    "tests/test_free_pool.py",
                    "tests/test_free_pool_route.py",
                    "tests/test_access_routing.py",
                    "-q",
                    "--tb=line",
                ],
                cwd=dest / "OpenMW",
                timeout=180,
            )
            blob = routed.stdout + routed.stderr
            self.assertEqual(routed.returncode, 0, blob[-4000:])
            found = re.search(r"(\d+) passed", blob)
            self.assertIsNotNone(found, blob[-500:])
            self.assertGreaterEqual(int(found.group(1)), 90)

    def test_cortex_netie_path_applies_on_main(self) -> None:
        patch = PATCHES / "cortex-netie-path.patch"
        self.assertTrue(patch.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Cortex"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/Cortex.git",
                dest,
                SIBLING_PINS["cortex"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            applied = _run(["git", "apply", str(patch)], cwd=dest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            path_py = dest / "CortexOS" / "constitution" / "cortex_path.py"
            self.assertTrue(path_py.is_file())
            blob = path_py.read_text(encoding="utf-8")
            self.assertIn("CODING_TOOLS", blob)
            self.assertIn("package name", blob)
            query = (dest / "CortexOS" / "api" / "dms_query.py").read_text(
                encoding="utf-8"
            )
            self.assertIn(
                "from CortexOS.constitution.cortex_path import RouteDenied, run_question",
                query,
            )
            runner = (dest / "CortexOS" / "execution" / "tool_runner.py").read_text(
                encoding="utf-8"
            )
            self.assertIn("CODING_TOOLS", runner)
            a2a = (dest / "CortexOS" / "api" / "a2a_routes.py").read_text(
                encoding="utf-8"
            )
            self.assertIn("a2a=True", a2a)
            probed = _run(
                [
                    sys.executable,
                    "-c",
                    "import sys; sys.path.insert(0, '.'); "
                    "from CortexOS.constitution.cortex_path import RouteDenied, run_question; "
                    "raised = False\n"
                    "try:\n"
                    "    run_question('minimal')\n"
                    "except RouteDenied as exc:\n"
                    "    raised = 'verified' in str(exc)\n"
                    "print('ok' if raised else 'no')",
                ],
                cwd=dest,
            )
            self.assertEqual(probed.returncode, 0, probed.stderr + probed.stdout)
            self.assertEqual(probed.stdout.strip(), "ok")

    def test_dms_demo_acl_resolve_applies_on_head(self) -> None:
        netie = PATCHES / "dms-netie-acl.patch"
        patch = PATCHES / "dms-demo-acl-resolve.patch"
        self.assertTrue(patch.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "dms"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/dms.git",
                dest,
                SIBLING_PINS["dms"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            # Independent of the access-guard patch: it applies on the bare pin ...
            alone = _run(["git", "apply", "--check", str(patch)], cwd=dest)
            self.assertEqual(alone.returncode, 0, alone.stderr)
            # ... and still applies after it, which is the order the series ships in.
            first = _run(["git", "apply", str(netie)], cwd=dest)
            self.assertEqual(first.returncode, 0, first.stderr)
            applied = _run(["git", "apply", str(patch)], cwd=dest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            src = (
                dest / "packages" / "executor" / "dms_executor" / "__init__.py"
            ).read_text(encoding="utf-8")
            self.assertIn("return resolve_session_acl(", src)
            self.assertIn("acl = self.demo_acl(", src)
            self.assertNotIn('row_predicates={t: "TRUE" for t in readable}', src)
            # The guard hooks from the first patch survive the second.
            self.assertGreaterEqual(src.count("_apply_netie_acl("), 5)

    def test_dms_netie_acl_applies_on_main(self) -> None:
        import ast

        patch = PATCHES / "dms-netie-acl.patch"
        self.assertTrue(patch.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "dms"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/dms.git",
                dest,
                SIBLING_PINS["dms"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            before = set(_run(["git", "ls-files", "tests"], cwd=dest).stdout.split())
            self.assertGreater(len(before), 100, "pin clone has no tests/ listing")
            applied = _run(["git", "apply", str(patch)], cwd=dest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            # R1 (docs/decisions/DR-PROPOSED-parked-patches-yield-to-sibling-tests.md):
            # the patch may add test files. It never edits one the sibling wrote.
            touched = re.findall(
                r"^diff --git a/(\S+) b/", patch.read_text(encoding="utf-8"), re.M
            )
            tests_touched = [name for name in touched if name.startswith("tests/")]
            self.assertTrue(tests_touched)
            for name in tests_touched:
                self.assertNotIn(name, before, f"patch edits a sibling test: {name}")
            pkg = dest / "packages" / "executor" / "dms_executor"
            mod = pkg / "netie_acl.py"
            self.assertTrue(mod.is_file())
            blob = mod.read_text(encoding="utf-8")
            self.assertIn("from netie.dms import", blob)
            live = (pkg / "__init__.py").read_text(encoding="utf-8")
            self.assertIn("_apply_netie_acl", live)
            # Every executor path that returns source rows calls the one entry.
            tree = ast.parse(live)
            methods = {
                node.name: node
                for cls in tree.body
                if isinstance(cls, ast.ClassDef) and cls.name == "Executor"
                for node in cls.body
                if isinstance(node, ast.FunctionDef)
            }

            def call_lines(fn: ast.AST, name: str) -> list[int]:
                return [
                    n.lineno
                    for n in ast.walk(fn)
                    if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Name)
                    and n.func.id == name
                ]

            for path in ("live_ask", "answer_user_sql", "_run_held_sql", "demo_ask"):
                self.assertIn(path, methods)
                self.assertTrue(
                    call_lines(methods[path], "_apply_netie_acl"),
                    f"Executor.{path} returns rows without the Netie Space gate",
                )
            # live_ask: beside dms's own ungranted-SQL refusal, before the envelope is stamped.
            gate = call_lines(methods["live_ask"], "_apply_netie_acl")[0]
            self.assertGreater(
                gate, call_lines(methods["live_ask"], "refuse_ungranted_answer")[0]
            )
            self.assertLess(gate, call_lines(methods["live_ask"], "stamp_engine_clock")[0])
            # The module has one gate: the envelope entry calls guard_live_answer,
            # which calls answer_or_abstain. No second rule beside it.
            acl_tree = ast.parse(blob)
            funcs = {
                node.name: node
                for node in acl_tree.body
                if isinstance(node, ast.FunctionDef)
            }
            self.assertTrue(call_lines(funcs["guard_envelope"], "guard_live_answer"))
            self.assertTrue(call_lines(funcs["guard_live_answer"], "answer_or_abstain"))
            self.assertTrue(call_lines(funcs["guard_live_answer"], "restate_relations"))
            # The new test file names every path it proves.
            paths_test = (dest / "tests" / "test_netie_acl_paths.py").read_text(
                encoding="utf-8"
            )
            for needle in (
                "test_every_live_ask_lane_is_gated_at_the_exit",
                "test_answer_user_sql_netie_gate_stops_what_dms_gate_missed",
                "test_held_sql_ungranted_abstains_even_if_the_held_grant_list_is_stale",
                "test_demo_ask_in_a_space_without_the_table_abstains",
                "test_hostile_or_malformed_sql_abstains",
                "test_granted_spellings_stand",
            ):
                self.assertIn(needle, paths_test)
            for added in (mod, dest / "tests" / "test_netie_acl_paths.py"):
                compile(added.read_text(encoding="utf-8"), str(added), "exec")
            spec = importlib.util.spec_from_file_location("netie_acl", mod)
            self.assertIsNotNone(spec)
            loaded = importlib.util.module_from_spec(spec)
            assert spec is not None and spec.loader is not None
            spec.loader.exec_module(loaded)
            out = loaded.answer_or_abstain(
                {"space-ops": frozenset({"inventory"})},
                "space-ops",
                "invoices",
                [{"id": 1}],
                warehouse_id="default",
                binds={"space-ops": "default"},
                sql="SELECT id FROM invoices",
            )
            self.assertEqual(out["status"], "ABSTAIN")
            chat = loaded.answer_or_abstain(
                {"space-ops": frozenset({"inventory"})},
                "space-ops",
                "inventory",
                [{"sku": "A"}],
                warehouse_id="default",
                binds={"space-ops": "default"},
                sql="SELECT sku FROM inventory",
                chat_mode=True,
            )
            self.assertEqual(chat["status"], "ABSTAIN")
            # Without dms installed the envelope gate cannot read the statement
            # (no parser), so it refuses: a missing parser never lets rows through.
            self.assertEqual(
                loaded.guard_live_answer(
                    space_id="space-ops",
                    granted=frozenset({"inventory"}),
                    warehouse_id="default",
                    sql="SELECT sku FROM inventory",
                    rows=[{"sku": "A"}],
                    route="sql",
                )["status"],
                "ABSTAIN",
            )

    def test_pointer_netie_hands_applies_on_main(self) -> None:
        hands = PATCHES / "pointer-netie-hands.patch"
        observe = PATCHES / "pointer-observe-guard.patch"
        self.assertTrue(hands.is_file() and observe.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Pointer"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/Pointer.git",
                dest,
                SIBLING_PINS["pointer"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            for patch in (hands, observe):
                applied = _run(["git", "apply", str(patch)], cwd=dest)
                self.assertEqual(
                    applied.returncode, 0, f"{patch.name}: {applied.stderr}"
                )
            blob = (dest / "electron" / "netie" / "netie_hands.js").read_text(
                encoding="utf-8"
            )
            self.assertIn("bindComputer", blob)
            self.assertIn("hosted computer", blob)
            self.assertIn("guardObserve", blob)
            uacc = (dest / "electron" / "netie" / "uacc.js").read_text(
                encoding="utf-8"
            )
            self.assertIn("filterExecutableSkills", uacc)
            self.assertIn("governed", uacc)
            probed = _run(["node", "test/netie-hands.test.js"], cwd=dest, timeout=60)
            self.assertEqual(probed.returncode, 0, probed.stdout + probed.stderr)
            self.assertIn("ok 6 passed", probed.stdout + probed.stderr)
            obs = _run(["node", "test/netie-observe.test.js"], cwd=dest, timeout=60)
            self.assertEqual(obs.returncode, 0, obs.stdout + obs.stderr)
            self.assertIn("ok 5 passed", obs.stdout + obs.stderr)
            native = _run(["node", "test/uacc.test.js"], cwd=dest, timeout=60)
            self.assertEqual(native.returncode, 0, native.stdout + native.stderr)
            self.assertIn("16 passed", native.stdout + native.stderr)

    def test_control_netie_board_applies_on_main(self) -> None:
        patch = PATCHES / "control-netie-board.patch"
        self.assertTrue(patch.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "netie-control"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/netie-control.git",
                dest,
                SIBLING_PINS["control"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            applied = _run(["git", "apply", str(patch)], cwd=dest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            mod = dest / "netie_control" / "netie_board.py"
            self.assertTrue(mod.is_file())
            blob = mod.read_text(encoding="utf-8")
            self.assertIn("from netie.control import", blob)
            app = (dest / "netie_control" / "app.py").read_text(encoding="utf-8")
            self.assertIn('"/v1/guacamole"', app)
            sources = (dest / "netie_control" / "sources.py").read_text(
                encoding="utf-8"
            )
            self.assertIn("guard_issue_board", sources)
            spec = importlib.util.spec_from_file_location("netie_board", mod)
            self.assertIsNotNone(spec)
            loaded = importlib.util.module_from_spec(spec)
            assert spec is not None and spec.loader is not None
            spec.loader.exec_module(loaded)
            with self.assertRaises(loaded.ControlDenied):
                loaded.guard_issue_board(
                    {"items": [{"id": "x", "kind": "rdp"}], "unreachable": []}
                )
            kept = loaded.guard_issue_board(
                {
                    "items": [
                        {
                            "repo": "Netie-AI/dms",
                            "number": 1,
                            "title": "acl wave",
                            "is_epic": True,
                            "blocked": False,
                        }
                    ],
                    "unreachable": [],
                }
            )
            self.assertEqual(kept["items"][0]["title"], "acl wave")
            # Past the budget the board degrades in the open. It does not go dark.
            self.assertIn("fit_issue_board(payload)", sources)
            page = (dest / "netie_control" / "render.py").read_text(encoding="utf-8")
            self.assertEqual(page.count("Left out: "), 2)  # server body and page script
            self.assertEqual(page.count("Withheld: "), 2)
            for count in (40, 60, 100):
                rows = [
                    {
                        "repo": "Netie-AI/Cortex",
                        "number": n,
                        "title": f"Board row {n:03d} ".ljust(64, "x"),
                        "url": f"https://github.com/Netie-AI/Cortex/issues/{n}",
                        "is_epic": False,
                        "blocked": False,
                        "assignees": [],
                        "kind": "issue",
                        "closed_at": "",
                    }
                    for n in range(1, count + 1)
                ]
                fitted = loaded.fit_issue_board({"items": rows, "unreachable": []})
                shown = fitted["shown"]
                self.assertEqual(fitted["fetched"], count)
                self.assertEqual(shown + fitted["omitted"] + fitted["withheld"], count)
                self.assertEqual(fitted["items"], rows[:shown])
                self.assertIs(loaded.guard_issue_board(fitted), fitted)
                if count == 40:
                    self.assertEqual((shown, fitted["truncated"]), (40, False))
                else:
                    self.assertTrue(0 < shown < count)
                    self.assertTrue(fitted["truncated"])
                    # The strict gate is unchanged: unfitted, the same rows still refuse.
                    with self.assertRaises(loaded.ControlDenied):
                        loaded.guard_issue_board({"items": rows, "unreachable": []})
            word = loaded.fit_issue_board(
                {
                    "items": [
                        {"repo": "Netie-AI/dms", "number": 1, "title": "fix prompt cache"},
                        {"repo": "Netie-AI/dms", "number": 2, "title": "acl wave"},
                    ],
                    "unreachable": [],
                }
            )
            self.assertEqual((word["shown"], word["withheld"], word["omitted"]), (1, 1, 0))
            self.assertNotIn("prompt", str(word["items"]))
            with self.assertRaises(loaded.ControlDenied):
                loaded.fit_issue_board(
                    {"items": [{"id": "x", "transcript": "secret"}], "unreachable": []}
                )
            skill_board = loaded.project_board(
                crew_index={"skills": [{"id": "S-0004", "source": "netie-kb"}]},
                ledger_peek=[],
                refusals=[],
            )
            skill = [c for c in skill_board["cards"] if c["kind"] == "skill"][0]
            self.assertEqual(skill["id"], "S-0004")
            with self.assertRaises(loaded.ControlDenied):
                loaded.project_board(
                    crew_index={
                        "skills": [
                            {
                                "id": "S-0001",
                                "source": "netie-kb",
                                "skill_body": "SECRET",
                            }
                        ]
                    },
                    ledger_peek=[],
                    refusals=[],
                )
            stitched = loaded.board_index(
                graph_index={
                    "runs": [{"id": "p1", "status": "open", "ticket_id": "T1"}]
                },
                factory_index={
                    "tickets": [{"id": "T1", "status": "open", "epic_id": "E1"}]
                },
                skills=[{"id": "S-0004", "source": "netie-kb"}],
            )
            kinds = {
                c["kind"]
                for c in loaded.project_board(
                    crew_index=stitched, ledger_peek=[], refusals=[]
                )["cards"]
            }
            self.assertEqual(kinds, {"run", "ticket", "skill"})
            with self.assertRaises(loaded.ControlDenied):
                loaded.board_index(
                    skills=[
                        {
                            "id": "S-0001",
                            "source": "netie-kb",
                            "skill_body": "SECRET",
                        }
                    ]
                )
            session = loaded.project_session(
                run={"id": "p1", "status": "open", "ticket_id": "T1"},
                todos=[],
                permissions=["warehouse.query"],
                skills=[{"id": "S-0004", "source": "netie-kb"}],
            )
            self.assertEqual(session["skill_ids"], ["S-0004"])
            self.assertNotIn("skill_body", str(session))
            with self.assertRaises(loaded.ControlDenied):
                loaded.project_session(
                    run={"id": "p1", "status": "open", "ticket_id": "T1"},
                    todos=[],
                    permissions=[],
                    skills=[
                        {
                            "id": "S-0001",
                            "source": "netie-kb",
                            "skill_body": "SECRET",
                        }
                    ],
                )

    def test_cortex_web_via_runner_applies_on_main(self) -> None:
        patch = PATCHES / "cortex-web-via-runner.patch"
        self.assertTrue(patch.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Cortex"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/Cortex.git",
                dest,
                SIBLING_PINS["cortex"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            applied = _run(["git", "apply", str(patch)], cwd=dest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            broker = (dest / "CortexOS" / "execution" / "agent_task.py").read_text(
                encoding="utf-8"
            )
            start = broker.index("def default_broker")
            end = broker.index("\ndef ", start + 1)
            body = broker[start:end]
            self.assertNotIn("WEB_TOOLS", body)
            self.assertNotIn("DISCOVERY_TOOLS", body)
            self.assertIn("run_tool_call", body)
            # Founder ruling 2026-11-20: web_fetch runs inside the runner with
            # Cortex's public-only guard forced, and only for the broker.
            self.assertIn("agent_builtins=True", body)
            runner = (dest / "CortexOS" / "execution" / "tool_runner.py").read_text(
                encoding="utf-8"
            )
            self.assertIn('AGENT_BUILTINS = frozenset({"web_fetch"})', runner)
            self.assertIn("web_tools.fetch(**kwargs, public_only=True)", runner)
            self.assertIn("agent_builtins: bool = False", runner)
            test_py = dest / "tests" / "dms" / "test_broker_no_skip.py"
            self.assertTrue(test_py.is_file())
            src = test_py.read_text(encoding="utf-8")
            self.assertIn("WEB_TOOLS", src)
            self.assertIn("default_broker", src)

    def test_cortex_role_execute_applies_on_main(self) -> None:
        patch = PATCHES / "cortex-role-execute.patch"
        self.assertTrue(patch.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Cortex"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/Cortex.git",
                dest,
                SIBLING_PINS["cortex"],
            )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            for prior in (
                PATCHES / "cortex-netie-path.patch",
                PATCHES / "cortex-web-via-runner.patch",
                patch,
                PATCHES / "cortex-observe-guard.patch",
            ):
                applied = _run(["git", "apply", str(prior)], cwd=dest)
                self.assertEqual(applied.returncode, 0, f"{prior.name}: {applied.stderr}")
            query = (dest / "CortexOS" / "api" / "dms_query.py").read_text(
                encoding="utf-8"
            )
            # Founder ruling 2026-11-20: /dms/query stays keyless. The route
            # carries no auth dependency; the write routes in the same module
            # and the chat routes stay gated. Run on Cortex's own stack, the
            # patch's test_dms_query_stays_keyless proves the keyless answer.
            self.assertIn(
                '    @app.post("/dms/query", response_model=DMSQueryResponse)\n', query
            )
            self.assertNotIn('require_role("viewer")', query)
            for route in ("propose-edit", "analyse-entry", "add-entry"):
                self.assertIn(
                    f'@app.post("/dms/{route}", '
                    'dependencies=[Depends(require_role("steward"))])',
                    query,
                )
            # Cortex HEAD gates /run itself (TRUST-01): the route takes an injected
            # dependency, app.py injects require_spend_key, and that is a steward
            # check. Assert all three links, not a string in dag_run.py.
            dag = (dest / "CortexOS" / "api" / "dag_run.py").read_text(encoding="utf-8")
            self.assertIn('@app.post("/run", dependencies=[Depends(auth)])', dag)
            app_py = (dest / "CortexOS" / "api" / "app.py").read_text(encoding="utf-8")
            self.assertIn(
                "register_dag_run_routes(app, spend_auth=require_spend_key)", app_py
            )
            pack_auth = (
                dest / "packs" / "dms" / "security" / "api_auth.py"
            ).read_text(encoding="utf-8")
            self.assertIn(
                'require_spend_key = require_role("steward", honor_auth_disabled=False)',
                pack_auth,
            )
            apps = (dest / "CortexOS" / "api" / "app_routes.py").read_text(
                encoding="utf-8"
            )
            self.assertIn('require_role("steward")', apps)
            chat = (dest / "CortexOS" / "api" / "chat_routes.py").read_text(
                encoding="utf-8"
            )
            self.assertIn('require_role("steward")', chat)
            self.assertEqual(chat.count('Depends(require_role("steward"))'), 2)
            self.assertEqual(chat.count('Depends(require_role("viewer"))'), 1)
            f7 = (dest / "tests" / "dms" / "test_f7_rbac.py").read_text(encoding="utf-8")
            self.assertIn("execute_modules_require_a_key", f7)
            self.assertIn("def test_dms_query_stays_keyless", f7)
            self.assertIn("res.status_code not in (401, 403)", f7)
            self.assertNotIn(
                'post("/dms/query", json={"question": "x"}).status_code == 401', f7
            )
            path_py = (dest / "CortexOS" / "constitution" / "cortex_path.py").read_text(
                encoding="utf-8"
            )
            self.assertIn("OBSERVE_TOOLS", path_py)
            self.assertIn("guard_observe", path_py)
            runner = (dest / "CortexOS" / "execution" / "tool_runner.py").read_text(
                encoding="utf-8"
            )
            self.assertIn("OBSERVE_TOOLS", runner)

    def test_kb_netie_index_applies_on_main(self) -> None:
        patch = PATCHES / "kb-netie-index.patch"
        self.assertTrue(patch.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Netie-KB"
            clone = _clone_pinned(
                "https://github.com/Netie-AI/Netie-KB.git",
                dest,
                SIBLING_PINS["kb"],
            )
            if (
                clone.returncode != 0
                and kb_clone_denied((clone.stderr or "") + (clone.stdout or ""))
                and kb_auth_skip_allowed()
            ):
                self.skipTest(
                    "Netie-KB private; set NETIE_KB_DEPLOY_KEY or NETIE_KB_TOKEN "
                    "to check kb-netie-index.patch"
                )
            self.assertEqual(clone.returncode, 0, clone.stderr)
            applied = _run(["git", "apply", str(patch)], cwd=dest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            server = (dest / "scripts" / "skill_server.py").read_text(encoding="utf-8")
            self.assertIn("def child_text", server)
            self.assertIn("from netie.kb import show_brief", server)
            self.assertIn("def index_rows", server)
            self.assertIn('"/index?kind="', server)
            probed = _run(
                ["python3", "tests/test_netie_index.py"], cwd=dest, timeout=60
            )
            self.assertEqual(probed.returncode, 0, probed.stdout + probed.stderr)


if __name__ == "__main__":
    unittest.main()
