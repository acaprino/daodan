"""Project-bound MCP service contracts over real Codebase Map artifacts."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import pytest
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import mcp_service
from daodan.core import snapshot


@pytest.fixture(autouse=True)
def publication_work(tmp_path, monkeypatch):
    from daodan.core import repository
    monkeypatch.setattr(repository, "default_work", lambda: tmp_path / "work")



class MapServiceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="map-mcp-service-")
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name).resolve()
        self.source = self.project / "src"
        self.source.mkdir()
        self.module = self.source / "module.py"
        self.module.write_text("LIMIT = 7\n\ndef selected():\n    return LIMIT\n", encoding="utf-8")
        self.service = mcp_service.MapService(self.project)

    def create(self, **options):
        # The engine pass has its own tests below; elsewhere it would add an
        # event and a background process to every run these tests create.
        options.setdefault("engine", False)
        return self.service.create_run("src", "example", **options)

    def test_first_rule_prompt_and_candidates_fit_even_with_one_oversized_item(self):
        from daodan.core import entries
        from daodan.core import system_brief
        from daodan.core import technologies
        self.create()
        long = "🌐" * 5000
        row = {"status": "candidate", "reader": "attributo", "shape": long, "site": long, "symbol": long,
               "label": long, "event": long, "handler_source": long, "handler": long}
        with mock.patch.object(entries, "cached_syntax", return_value=[row]), \
             mock.patch.object(technologies, "ensure", return_value={"units": [{"technologies": [long]}]}):
            candidate = self.service.flows("example", entry_offset=0)
            self.assertTrue(candidate["candidates"][0]["truncated"])
            rule_prompt = self.service.flows("example")
            self.assertEqual(rule_prompt["technologies_remaining"], 1)
            for answer in (candidate, rule_prompt):
                self.assertLessEqual(len(json.dumps(answer)), system_brief.LIMIT)

    @pytest.mark.usefixtures("real_stack")
    def test_the_links_the_service_answers_hold_the_services_of_the_stack_whether_its_record_is_missing_or_stale(self):
        (self.source / "requirements.txt").write_text("stripe==14.3.0\n", encoding="utf-8")
        self.create()
        [record] = self.project.rglob("technologies.json")
        stale = {"schema": json.loads(record.read_text(encoding="utf-8"))["schema"], "inputs_digest": "an older one",
                 "technologies": [], "modules": []}
        for state in ("missing", "stale"):
            record.unlink(missing_ok=True)
            if state == "stale":
                record.write_text(json.dumps(stale), encoding="utf-8")
            answer = self.service.flows("example", rules=[])
            self.assertIn("stripe", [e["id"] for e in answer["external"]], state)

    def test_run_creation_starts_the_engine_pass_and_status_reports_it(self):
        from daodan.core import engine_pass
        child = mock.Mock(pid=os.getpid())
        with mock.patch.object(engine_pass, "engine_command", return_value=["engine"]), \
                mock.patch.object(engine_pass, "_spawn_detached", return_value=child):
            created = self.create(engine=True)
        self.assertEqual(created["engine"]["state"], "running")
        self.assertIn("coverage", created["engine"])
        events = [item["event"] for item in self.service.events("example")["events"]]
        self.assertIn("engine_started", events)
        self.assertEqual(self.service.status("example")["engine"]["state"], "running")

    def test_stopping_a_run_ends_its_engine_pass_and_keeps_it_stopped(self):
        from daodan.core import engine_pass
        child = mock.Mock(pid=4242)
        with mock.patch.object(engine_pass, "engine_command", return_value=["engine"]), \
                mock.patch.object(engine_pass, "_spawn_detached", return_value=child), \
                mock.patch.object(engine_pass, "_process_alive", return_value=True):
            self.create(engine=True)
            with mock.patch.object(engine_pass, "_terminate_tree") as terminate:
                stopped = self.service.stop("example", "owner stopped the run")
            terminate.assert_called_once_with(4242)
        self.assertEqual(stopped["engine"]["state"], "stopped")
        events = [item["event"] for item in self.service.events("example")["events"]]
        self.assertIn("engine_stopped", events)
        with mock.patch.object(engine_pass, "_spawn_detached") as spawn:
            repaired = self.service.index("example")
        spawn.assert_not_called()
        self.assertEqual((repaired["engine"]["state"], repaired["engine"]["action"]), ("stopped", "none"))

    def test_a_missing_engine_is_an_event_and_a_state_never_a_failed_run(self):
        from daodan.core import engine_pass
        with mock.patch.object(engine_pass, "stage_command", return_value=None),                 mock.patch.object(engine_pass, "_spawn_detached") as spawn:
            created = self.create(engine=True)
        spawn.assert_not_called()
        self.assertEqual(created["engine"]["state"], "unavailable")
        events = [item["event"] for item in self.service.events("example")["events"]]
        self.assertIn("engine_unavailable", events)
        self.assertEqual(self.service.index("example", check=True)["engine"]["state"], "unavailable")

    def test_run_commands_reach_the_engine_pass_which_runs_them_unless_told_none(self):
        """What the dynamic step runs is an argument of `create_run` and `index`: nothing said (None) leaves the pass
        its own default, which runs, and `none` turns it off; a value that is not one of `dynamic.RUN_COMMANDS` is
        refused before any snapshot, and `check` never runs anything."""
        from daodan.core import resolve_edges
        with mock.patch.object(resolve_edges, "ensure_edges",
                               return_value={"state": "running", "action": "started", "pid": 1}) as ensure:
            self.create(engine=True)
            self.service.index("example", run_commands="preselected")
            self.service.index("example")
            self.service.index("example", run_commands="none")
            self.service.index("example", again=True)
        self.assertEqual([call.kwargs["run_commands"] for call in ensure.call_args_list],
                         [None, "preselected", None, "none", None])
        self.assertEqual(ensure.call_args.kwargs["again"], True)
        self.assertEqual({Path(call.args[0]).resolve() for call in ensure.call_args_list},
                         {(self.run_dir / "snapshot/manifest.sqlite").resolve()})
        with self.assertRaisesRegex(ValueError, "run_commands"):
            self.service.index("example", run_commands="all")
        for asked in ({"run_commands": "preselected"}, {"again": True}):
            with self.assertRaisesRegex(ValueError, "check starts nothing"):
                self.service.index("example", check=True, **asked)
        self.service.index("example", check=True, run_commands="none")  # nothing to run: a check all the same
        with self.assertRaisesRegex(ValueError, "run_commands"):
            self.service.create_run("src", "other", engine=False, run_commands="all")
        self.assertFalse((self.project / ".daodan/map/runs/other").exists())

    def context_request(self):
        from daodan.core.snapshot_store import open_snapshot
        with open_snapshot(self.run_dir / 'snapshot/manifest.sqlite') as manifest:
            file = self.module.relative_to(Path(manifest['root'])).as_posix()
        return {'schema': 'daodan/context-request/v1', 'task_id': 'mcp-context',
            'intent': 'analysis', 'query': '', 'read_boundary': ['.'], 'write_boundary': [],
            'anchors': [{'entity_id': file + '::selected'}], 'base': None, 'candidate': None,
            'diff': [], 'proposed_edits': [], 'mandatory_requirements': [], 'required_gates': [{'id': 'tests'}],
            'budget': {'max_candidates': 100, 'max_edges': 1000, 'max_rounds': 100,
                'max_seconds': 120, 'max_input_tokens': 100000, 'max_output_tokens': 100000},
            'policy_version': 'scope-v1'}

    def test_context_uses_bound_non_git_run_and_returns_compact_immutable_artifacts(self):
        self.create()
        request = self.context_request()
        recipient = {'id': 'host', 'available_tokens': 100000, 'reserve_tokens': 1000,
                     'max_chars': 100000, 'max_evaluations': 100, 'policy': 'ordered'}
        result = self.service.context('example', request, recipient)
        packet = json.loads(Path(result['path']).read_text(encoding='utf8'))
        self.assertEqual(result['status'], 'ready')
        self.assertNotIn('blocks', result)
        self.assertNotIn('input', result)
        self.assertIn('return LIMIT', packet['input'])
        self.assertFalse(packet['budget']['dispatch_verified'])
        self.assertTrue(Path(result['cursor_path']).is_file())
        request['candidate'] = {'manifest': str(self.project / 'foreign.sqlite')}
        with self.assertRaises(ValueError):
            self.service.context('example', request, recipient)

    def test_context_output_and_resume_paths_cannot_escape_run(self):
        self.create()
        recipient = {'id': 'host', 'available_tokens': 100000, 'reserve_tokens': 0,
                     'max_chars': 100000, 'max_evaluations': 100}
        for output in ['../outside', str(self.project / 'outside')]:
            with self.subTest(output=output), self.assertRaises(ValueError):
                self.service.context('example', self.context_request(), recipient, out=output)
        with self.assertRaises(ValueError):
            self.service.context('example', self.context_request(), recipient, cursor='../outside.json')
        with self.assertRaises(ValueError):
            self.service.context('example', self.context_request(), recipient, embedding_result='../outside.json')

    def test_context_base_is_resolved_by_run_identity(self):
        self.create()
        self.service.create_run('src', 'candidate', engine=False)
        recipient = {'id': 'host', 'available_tokens': 100000, 'reserve_tokens': 0,
                     'max_chars': 100000, 'max_evaluations': 100}
        result = self.service.context('candidate', self.context_request(), recipient, base_run_id='example')
        packet = json.loads(Path(result['path']).read_text(encoding='utf8'))
        self.assertIsNotNone(packet['engine_callee_drift'])
        self.assertIn('base_engine_premap', packet['indices'])
        self.assertIn('engine_premap', packet['indices'])

    def test_context_resume_has_same_input_through_cli_and_service(self):
        from daodan.core.snapshot_store import open_snapshot
        self.create()
        request = self.context_request()
        recipient = {'id': 'host', 'available_tokens': 100000, 'reserve_tokens': 1000,
                     'max_chars': 100000, 'max_evaluations': 100}
        first = self.service.context('example', request, recipient)
        via_service = self.service.context('example', request, recipient, out='service-resume', cursor=first['cursor'])
        manifest = self.run_dir / 'snapshot/manifest.sqlite'
        with open_snapshot(manifest) as store:
            authority = {'root': str(self.project), 'source_root': str(Path(store['root'])),
                         'read_boundary': [store['target']], 'write_boundary': []}
        for name, value in [('request', request), ('recipient', recipient), ('authority', authority)]:
            self.write('snapshot/' + name + '.json', json.dumps(value))
        run = subprocess.run([sys.executable, '-B', '-m', 'daodan.core.snapshot', 'context', str(manifest),
            '--request', str(manifest.parent / 'request.json'), '--recipient', str(manifest.parent / 'recipient.json'),
            '--authority', str(manifest.parent / 'authority.json'), '--out', str(manifest.parent / 'cli-resume'),
            '--cursor', first['cursor_path']], cwd=SCRIPTS.parents[1], capture_output=True, text=True, encoding='utf8')
        self.assertEqual(run.returncode, 0, run.stderr)
        via_cli = json.loads(run.stdout)
        self.assertEqual(via_cli['sha256'], via_service['sha256'])
        self.assertEqual(via_cli['status'], via_service['status'])

    def test_context_git_subproject_cannot_read_sibling_source(self):
        from daodan.core import retrieval
        from daodan.core import source_reader
        subprocess.run(['git', 'init', str(self.project)], capture_output=True, check=True)
        (self.project / 'outside.py').write_bytes(b'OUTSIDE_PROJECT_SENTINEL = 999\n')
        self.create()
        request = self.context_request()
        request.update(query='selected', anchors=[], read_boundary=['src'])
        service = mcp_service.MapService(self.source)
        service.create_run('.', 'subproject', engine=False)
        manifest = self.source / '.daodan/map/runs/subproject/snapshot/manifest.sqlite'
        retrieval.refresh_index(manifest, manifest.parent / 'retrieval.sqlite')
        recipient = {'id': 'host', 'available_tokens': 100000, 'reserve_tokens': 1000,
                     'max_chars': 100000, 'max_evaluations': 200}
        original = source_reader.read_packet
        def bounded(store, requests, **options):  # also `mask_named`, which the context packet passes
            self.assertTrue(all(r['path'].startswith('src/') for r in requests))
            return original(store, requests, **options)
        with mock.patch.object(source_reader, 'read_packet', side_effect=bounded):
            result = service.context('subproject', request, recipient)
        self.assertEqual(result['status'], 'ready')
        packet = json.loads(Path(result['path']).read_text(encoding='utf8'))
        self.assertIn('return LIMIT', packet['input'])
        self.assertNotIn('OUTSIDE_PROJECT_SENTINEL', packet['input'])
        request['read_boundary'] = ['.']
        with self.assertRaises(ValueError):
            service.context('subproject', request, recipient)

    def test_engine_paths_are_run_bound_and_missing_pass_is_explicit(self):
        self.create()
        for value in ("../escape.sqlite", str(self.project / "escape.sqlite"), "manifest.sqlite"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.service.graph("example", engine_store=value)
        graph = self.service.graph("example", engine_store="engine-edges.sqlite")
        self.assertEqual(graph["edge_view"]["coverage"]["status"], "missing_store")
        impact = self.service.edit_impact("example", ["src/module.py::selected"],
                                          engine_store="engine-edges.sqlite")
        self.assertEqual(impact["freshness_basis"], "lexical")
        compared = self.service.stale_callers(
            "example", "example", base_engine_store="engine-edges.sqlite",
            candidate_engine_store="engine-edges.sqlite")
        self.assertEqual(compared["engine_callee_drift"]["status"], "unavailable")

    def test_engine_store_symlink_is_rejected_before_query(self):
        self.create()
        outside = self.project / "outside.sqlite"
        outside.write_bytes(b"not an engine store")
        try:
            (self.run_dir / "snapshot/engine-edges.sqlite").symlink_to(outside)
        except OSError:
            self.skipTest("host does not allow symlinks")
        with self.assertRaises(ValueError):
            self.service.graph("example")

    @property
    def run_dir(self):
        return self.project / ".daodan/map/runs/example"

    def write(self, name, value="# Read and cited evidence\n"):
        path = self.run_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8", newline="")

    def deliver(self, *phases):
        self.write("knowledge/navigation.md")
        self.write("knowledge/documentation-leads.md")
        for phase in phases:
            self.write(snapshot.PHASE_FILES[phase - 1])

    def test_scope_and_creation_prepare_real_snapshot_without_starting_an_agent(self):
        self.assertEqual(self.service.scope("src")["files"], 1)
        result = self.create()
        self.assertEqual(result["state"]["mode"], "classic")
        self.assertEqual(result["state"]["delivery"]["run_phases"], list(range(8)))
        self.assertFalse(result["check"]["complete"])
        from daodan.core.snapshot_store import open_snapshot, resolve_run_snapshot
        self.assertEqual(result["state"]["snapshot"]["format"], "sqlite")
        with open_snapshot(resolve_run_snapshot(self.run_dir, result["state"])) as manifest:
            self.assertEqual(manifest.file_count, 1)
        registry = json.loads((self.project / ".daodan/map/runs.json").read_text())
        self.assertEqual(registry["active"][0]["run_id"], "example")
        self.assertFalse((self.run_dir / "01-structure.md").exists())

    def test_scope_keeps_the_git_and_dot_perimeter_and_counts_an_environment_file(self):
        (self.source / ".private").mkdir()
        (self.source / ".private/hidden.py").write_text("raise RuntimeError()")
        (self.source / ".env").write_text("PORT=8000")  # a file of the project as any other
        self.assertEqual(self.service.scope("src")["files"], 2)
        self.assertIn(".private", str(self.service.scope("src")["scope"]))

    def test_output_root_spellings_and_resolved_aliases_are_refused(self):
        self.create()
        for target in (".DAODAN", ".Daodan/map/runs/example"):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "analysis output"):
                self.service.scope(target)
        alias = self.project / "archive-alias"
        alias.mkdir()
        resolved_root = self.service.root.resolve()
        original = Path.resolve
        def resolve(path, *args, **kwargs):
            if path == alias:
                return resolved_root
            return original(path, *args, **kwargs)
        with mock.patch.object(Path, "resolve", resolve), self.assertRaisesRegex(ValueError, "analysis output"):
            self.service.scope("archive-alias")
        (self.project / ".github").mkdir()
        (self.project / ".github/ci.yml").write_text("name: Example\n")
        self.assertEqual(self.service.scope(".github")["files"], 1)

    def test_invalid_target_and_run_identity_make_no_output(self):
        for target in ("../outside", str(self.source), "src/../src", "src\\module.py", ".daodan/map"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.service.create_run(target, "example", engine=False)
        for run_id in ("..", "../foreign", "a/b", "A", "con", "a:b", ""):
            with self.subTest(run_id=run_id), self.assertRaises(ValueError):
                self.service.create_run("src", run_id, engine=False)
        self.assertFalse((self.project / ".daodan/map").exists())

    def test_flag_validation_and_collision_preserve_existing_run(self):
        for options in ({"depth": "huge"}, {"critical": 1}, {"comments": "yes"},
                        {"phase": True}, {"phase": 7}, {"stop_after": 0},
                        {"phase": 2, "docs_only": True}, {"phase": 2, "stop_after": 3}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.create(**options)
        self.create()
        before = (self.run_dir / "state.json").read_bytes()
        with self.assertRaises(ValueError):
            self.create()
        self.assertEqual((self.run_dir / "state.json").read_bytes(), before)

    def test_source_queries_use_own_manifest_and_reject_changed_bytes(self):
        self.create()
        packet = self.service.outline("example", pattern="selected")
        path = packet["items"][0]["path"]
        packet = self.service.read("example", [{"path": path, "symbols": ["selected"]}])
        self.assertIn("return LIMIT", json.dumps(packet))
        self.assertEqual(self.service.graph("example", [path])["schema"], "xray/source-graph/v1")
        self.module.write_text("def selected():\n    return 99\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.service.read("example", [{"path": path, "full_file": True}])

    def test_diff_is_read_only_and_observes_real_source_changes(self):
        self.create()
        before = {path.relative_to(self.run_dir).as_posix(): path.read_bytes()
                  for path in self.run_dir.rglob("*") if path.is_file()}
        self.assertTrue(self.service.diff("example")["unchanged"])
        self.module.write_text("LIMIT = 9\n\ndef selected():\n    return LIMIT\n", encoding="utf-8")
        result = self.service.diff("example")
        self.assertTrue(result["files"]["modified"])
        after = {path.relative_to(self.run_dir).as_posix(): path.read_bytes()
                 for path in self.run_dir.rglob("*") if path.is_file()}
        self.assertEqual(before, after)

    def test_diff_reports_raw_newline_changes_even_when_claim_hashes_are_unchanged(self):
        self.module.write_bytes(b"def selected():\n    return 7\n")
        self.create()
        self.module.write_bytes(b"def selected():\r\n    return 7\r\n")
        result = self.service.diff("example")
        self.assertEqual(result["files"]["modified"], [])
        self.assertTrue(result["raw_changed"])
        self.assertFalse(result["unchanged"])

    def test_unknown_state_flag_and_unowned_delivery_path_are_refused(self):
        self.create()
        path = self.run_dir / "state.json"
        original = json.loads(path.read_text())
        state = json.loads(json.dumps(original))
        state["flags"]["run_arbitrary_command"] = "anything"
        path.write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            self.service.status("example")
        state = original
        state["delivery"]["artifacts"]["../foreign.txt"] = {"phase": 1, "status": "produced"}
        path.write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            self.service.status("example")

    def test_completed_checkpoint_requires_phase_outputs_and_keeps_run_open(self):
        self.create()
        before = (self.run_dir / "state.json").read_bytes()
        with self.assertRaises(ValueError):
            self.service.checkpoint("example", 1, "phase_completed")
        self.assertEqual((self.run_dir / "state.json").read_bytes(), before)
        self.deliver(1)
        result = self.service.checkpoint("example", 1, "phase_completed", "Structure delivered")
        self.assertIn(1, result["state"]["completed_phases"])
        self.assertEqual(result["state"]["status"], "in_progress")
        self.assertFalse(result["check"]["may_publish"])
        self.write("01-structure.md", "<!-- xray:stale -->\n# stale claim\n")
        with self.assertRaises(ValueError):
            self.service.checkpoint("example", 1, "phase_completed")

    def test_phase_zero_requires_both_knowledge_files_and_controls_are_strict(self):
        self.create(depth="lite")
        self.write("knowledge/navigation.md")
        with self.assertRaises(ValueError):
            self.service.checkpoint("example", 0, "phase_completed")
        self.write("knowledge/documentation-leads.md")
        self.service.checkpoint("example", 0, "phase_completed")
        for phase, event in ((3, "phase_started"), (True, "phase_started"),
                             (1, "complete"), (8, "phase_completed")):
            with self.subTest(phase=phase, event=event), self.assertRaises(ValueError):
                self.service.checkpoint("example", phase, event)

    def test_events_replay_with_cursor_and_cross_process_serialization(self):
        self.create()
        script = ("import sys;from daodan.core.mcp_service import MapService;"
                  "MapService(sys.argv[1]).checkpoint('example',1,'phase_started',sys.argv[2])")
        def invoke(index):
            proc = subprocess.run([sys.executable, "-B", "-c", script,
                                   str(self.project), str(index)], cwd=SCRIPTS.parents[1], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(invoke, range(6)))
        first = self.service.events("example", limit=2)
        self.assertEqual(len(first["events"]), 2)
        self.assertTrue(first["has_more"])
        rest = self.service.events("example", after=first["next_cursor"])
        events = first["events"] + rest["events"]
        self.assertEqual([item["cursor"] for item in events], list(range(1, 8)))
        self.assertEqual({item["message"] for item in events[1:]}, {str(i) for i in range(6)})
        self.assertFalse(self.service.events("example", after=events[-1]["cursor"])["events"])

    def test_event_input_validation_and_read_after_restart(self):
        self.create()
        self.service.checkpoint("example", 1, "blocked", "Need host recovery")
        fresh = mcp_service.MapService(self.project)
        self.assertEqual(fresh.events("example")["events"][-1]["event"], "blocked")
        for values in ({"after": -1}, {"after": True}, {"limit": 0}, {"limit": 1001}):
            with self.subTest(values=values), self.assertRaises(ValueError):
                fresh.events("example", **values)

    def test_events_and_status_follow_the_analysis_pipeline_of_the_run(self):
        from daodan.core.pipeline import events as pipeline_events
        self.create()
        journal = self.service.root / "runs/example/snapshot" / pipeline_events.JOURNAL
        # The run's creation runs the stack, the scan and the entry points without the container (pipeline spec, section 6).
        progress = self.service.status("example")["progress"]
        self.assertEqual((progress["step"], progress["done"]), ("find_entry_points", progress["total"]))
        start = len(pipeline_events.read(journal)[0])
        bus = pipeline_events.Bus(journal)
        bus.emit("step.started", "find_modules", step="find_modules")
        bus.progress("link_calls", 1, 3, analyzer="python", phase="index")
        bus.progress("link_calls", 2, 3, analyzer="python", phase="graph")
        bus.emit("log", "x" * (mcp_service.MAX_MESSAGE + 5), step="link_calls", analyzer="python", level="debug")
        service_events = self.service.events("example")["events"]
        first = self.service.events("example", limit=2, pipeline_after=start)
        self.assertEqual(first["events"], service_events[:2])
        self.assertEqual([item["kind"] for item in first["pipeline"]["events"]], ["step.started", "progress"])
        self.assertEqual((first["pipeline"]["next_cursor"], first["pipeline"]["has_more"]), (start + 2, True))
        rest = self.service.events("example", pipeline_after=first["pipeline"]["next_cursor"])
        self.assertEqual([item["kind"] for item in rest["pipeline"]["events"]], ["progress", "log"])
        self.assertEqual(len(rest["pipeline"]["events"][-1]["message"]), mcp_service.MAX_MESSAGE)
        self.assertEqual((rest["pipeline"]["next_cursor"], rest["pipeline"]["has_more"]), (start + 4, False))
        self.assertFalse(self.service.events("example", pipeline_after=start + 4)["pipeline"]["events"])
        progress = self.service.status("example")["progress"]
        self.assertEqual({key: progress[key] for key in ("step", "analyzer", "done", "total", "phase")},
                         {"step": "link_calls", "analyzer": "python", "done": 2, "total": 3, "phase": "graph"})
        for values in ({"pipeline_after": -1}, {"pipeline_after": True}, {"pipeline_after": start + 5}):
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.service.events("example", **values)

    def test_pipeline_cursor_advances_over_a_damaged_line(self):
        from daodan.core.pipeline import events
        self.create()
        journal = self.service.root / "runs/example/snapshot" / events.JOURNAL
        _, start = events.read(journal)
        with journal.open("ab") as stream:
            stream.write(b"incomplete event from an earlier writer\n")
        events.Bus(journal).emit("step.finished", "done", step="assemble_graph")

        page = self.service.events("example", limit=1, pipeline_after=start)["pipeline"]
        self.assertEqual(page, {"events": [], "next_cursor": start + 1, "has_more": True})
        page = self.service.events("example", limit=1, pipeline_after=page["next_cursor"])["pipeline"]
        self.assertEqual([event["kind"] for event in page["events"]], ["step.finished"])
        self.assertEqual((page["next_cursor"], page["has_more"]), (start + 2, False))

    def test_invalid_checkpoint_event_and_read_requests_fail_as_value_errors(self):
        self.create()
        with self.assertRaises(ValueError):
            self.service.checkpoint("example", 1, ["phase_started"])
        for requests in (None, {}, [], [{"path": "../outside.py", "full_file": True}]):
            with self.subTest(requests=requests), self.assertRaises(ValueError):
                self.service.read("example", requests)

    def test_event_write_failure_preserves_observable_canonical_change(self):
        self.create()
        with mock.patch.object(mcp_service.MapService, "_event", side_effect=OSError("journal unavailable")):
            with self.assertRaises(OSError):
                self.service.checkpoint("example", 1, "phase_started")
        self.assertEqual(self.service.status("example")["state"]["current_phase"], 1)
        self.assertEqual(len(self.service.events("example")["events"]), 1)

    def test_queries_read_existing_team_run_without_creating_worker_or_phase_outputs(self):
        self.create()
        state = json.loads((self.run_dir / "state.json").read_text())
        state.update(mode="team", partitions=[], agents_spawned=[])
        state.pop("delivery")
        (self.run_dir / "state.json").write_text(json.dumps(state))
        self.service._command("prepare", self.run_dir)
        self.assertEqual(self.service.status("example")["state"]["mode"], "team")
        self.assertTrue(self.service.outline("example")["items"])
        self.assertFalse((self.run_dir / "08-interconnect-map.md").exists())

    def test_stop_preserves_evidence_and_resume_uses_existing_gate(self):
        self.create(stop_after=2)
        self.deliver(1, 2)
        prior = (self.run_dir / "01-structure.md").read_bytes()
        stopped = self.service.stop("example", "Host stopped workers")
        self.assertEqual(stopped["state"]["status"], "partial")
        self.assertEqual(self.service.runs()["registry"]["active"], [])
        resumed = self.service.resume("example")
        self.assertEqual(resumed["state"]["delivery"]["resume_from"], 3)
        self.assertEqual((self.run_dir / "01-structure.md").read_bytes(), prior)
        self.assertEqual(resumed["state"]["delivery"]["artifacts"]["01-structure.md"]["status"], "inherited")

    def test_resume_clears_blocker_and_aligns_progress_with_canonical_start(self):
        self.create()
        initial_flags = self.service.status("example")["state"]["flags"]
        self.service.checkpoint("example", 1, "blocked", "Worker cannot continue")
        self.service.stop("example", "Workers stopped")
        resumed = self.service.resume("example")
        self.assertEqual(resumed["state"]["status"], "in_progress")
        self.assertNotIn("blocker", resumed["state"])
        self.assertEqual(resumed["state"]["delivery"]["resume_from"], 0)
        self.assertEqual(resumed["state"]["current_phase"], 0)
        self.assertEqual(resumed["state"]["flags"], initial_flags)
        self.deliver(1, 2, 4)
        for phase in (1, 2, 4):
            self.service.checkpoint("example", phase, "phase_completed")
        before = (self.run_dir / "01-structure.md").read_bytes()
        self.service.stop("example", "Workers stopped again")
        resumed = self.service.resume("example", phase=2)
        self.assertEqual(resumed["state"]["current_phase"], 2)
        self.assertEqual(resumed["state"]["completed_phases"], [0, 1])
        self.assertEqual(resumed["state"]["delivery"]["artifacts"]["01-structure.md"]["status"], "inherited")
        self.assertEqual((self.run_dir / "01-structure.md").read_bytes(), before)
        self.assertEqual(resumed["state"]["flags"], initial_flags)

    def test_deleted_directory_keeps_history_diff_and_stop_available(self):
        self.create()
        recorded = self.service.events("example")
        shutil.rmtree(self.source)
        result = self.service.status("example")
        self.assertFalse(result["source_available"])
        self.assertIsNone(result["check"])
        self.assertTrue(result["check_unavailable"])
        self.assertEqual(self.service.events("example"), recorded)
        self.assertEqual(len(self.service.diff("example")["files"]["removed"]), 1)
        for operation in (lambda: self.service.read("example", [{"path": "module.py", "full_file": True}]),
                          lambda: self.service.graph("example"), lambda: self.service.resume("example"),
                          lambda: self.service.publish("example")):
            with self.assertRaises(ValueError):
                operation()
        self.assertEqual(self.service.stop("example", "Host workers stopped")["state"]["status"], "partial")
        self.assertEqual(self.service.runs()["registry"]["active"], [])

    def test_renamed_directory_with_forbidden_file_name_remains_observable(self):
        directory = self.project / "secret-service"
        directory.mkdir()
        (directory / "module.py").write_text("def selected():\n    return 1\n")
        self.service.create_run("secret-service", "example", engine=False)
        recorded = self.service.events("example")
        directory.rename(self.project / "renamed-service")
        self.assertFalse(self.service.status("example")["source_available"])
        self.assertEqual(self.service.events("example"), recorded)
        self.assertEqual(self.service.stop("example", "Workers stopped")["state"]["status"], "partial")

    def test_missing_target_does_not_bypass_delivery_project_binding(self):
        self.create()
        shutil.rmtree(self.source)
        state = json.loads((self.run_dir / "state.json").read_text())
        state["delivery"]["binding"]["project"] = str(self.project.parent / "foreign")
        (self.run_dir / "state.json").write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            self.service.status("example")

    def test_deleted_single_file_and_directory_in_standalone_and_nested_repositories(self):
        for mode in ("standalone", "nested"):
            for kind in ("file", "directory"):
                run_id = f"{mode}-{kind}"
                directory = self.project / run_id
                directory.mkdir()
                source = directory / "module.py"
                source.write_text("def selected():\n    return 1\n")
                if mode == "nested":
                    if not shutil.which("git"):
                        continue
                    subprocess.run(["git", "init", str(directory)], check=True, capture_output=True)
                target = f"{run_id}/module.py" if kind == "file" else run_id
                with self.subTest(mode=mode, kind=kind), mock.patch.dict(
                        os.environ, {"GIT_CEILING_DIRECTORIES": str(self.project.parent)}):
                    self.service.create_run(target, run_id, engine=False)
                    source.unlink() if kind == "file" else shutil.rmtree(directory)
                    result = self.service.status(run_id)
                    self.assertFalse(result["source_available"])
                    self.assertIsNone(result["check"])
                    self.assertEqual(len(self.service.diff(run_id)["files"]["removed"]), 1)
                    self.assertTrue(self.service.events(run_id)["events"])
                    self.assertEqual(self.service.stop(run_id, "Workers stopped")["state"]["status"], "partial")

    def test_existing_absolute_stored_targets_keep_canonical_classic_and_team_compatibility(self):
        self.create()
        for mode in ("classic", "team"):
            state = json.loads((self.run_dir / "state.json").read_text())
            state.update(target=str(self.source), mode=mode)
            if mode == "team":
                state.update(partitions=[], agents_spawned=[])
            state.pop("delivery")
            (self.run_dir / "state.json").write_text(json.dumps(state))
            self.service._command("prepare", self.run_dir)
            self.assertEqual(snapshot.check_delivery(self.run_dir)["mode"], mode)
            result = self.service.status("example")
            self.assertEqual(result["state"]["mode"], mode)
            self.assertEqual(result["state"]["target"], str(self.source))
            self.assertEqual(self.service.runs()["runs"][0]["run_id"], "example")
        for operation in (lambda: self.service.scope(str(self.source)),
                          lambda: self.service.create_run(str(self.source), "foreign", engine=False)):
            with self.assertRaises(ValueError):
                operation()
        state = json.loads((self.run_dir / "state.json").read_text())
        state["target"] = str(self.project.parent / "foreign")
        state["delivery"]["binding"]["target"] = state["target"]
        (self.run_dir / "state.json").write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            self.service.status("example")

    def test_resume_refuses_changed_source_without_rewriting_existing_state(self):
        self.create(stop_after=2)
        self.deliver(1, 2)
        self.module.write_text("def other():\n    return 1\n", encoding="utf-8")
        before = (self.run_dir / "state.json").read_bytes()
        with self.assertRaises(ValueError):
            self.service.resume("example")
        self.assertEqual((self.run_dir / "state.json").read_bytes(), before)

    def test_publish_requires_real_delivery_and_rejects_changed_source(self):
        self.create()
        refused = self.service.publish("example")
        self.assertFalse(refused["published"])
        self.assertNotIn("project", refused)
        self.assertFalse((self.project / ".daodan/map/07-final-report.md").exists())
        self.deliver(1, 2, 3, 4, 5, 6, 7)
        result = self.service.publish("example")
        self.assertTrue(result["published"])
        saved = result["project"]
        self.assertEqual((saved["state"], saved["rev"]), ("done", 1), saved)
        self.assertTrue(Path(saved["path"]).is_file())
        self.assertFalse(Path(saved["path"]).is_relative_to(self.project))
        self.assertEqual(self.service.status("example")["state"]["status"], "complete")
        self.assertEqual(self.service.runs()["registry"]["latest_completed"], "example")
        for operation in (lambda: self.service.stop("example", "stale stop"),
                          lambda: self.service.checkpoint("example", 1, "phase_started")):
            with self.assertRaises(ValueError):
                operation()
        self.module.write_text("def changed():\n    pass\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.service.publish("example")

    def test_artifact_reads_declared_content_and_refuses_unowned_paths(self):
        self.create()
        self.deliver(1)
        self.assertEqual(self.service.artifact("example", "01-structure.md")["content"],
                         "# Read and cited evidence\n")
        self.write("foreign.txt", "not a declared artifact")
        for name in ("../src/module.py", "foreign.txt", "snapshot/manifest.json", "knowledge/", "state.json"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.service.artifact("example", name)

    def test_artifact_content_is_capped_with_whole_file_digest(self):
        self.create()
        self.deliver(1)
        body = "x" * (mcp_service.MAX_ARTIFACT_BYTES + 10)
        self.write("01-structure.md", body)
        packet = self.service.artifact("example", "01-structure.md")
        self.assertTrue(packet["truncated"])
        self.assertEqual(packet["bytes"], len(body))
        self.assertEqual(len(packet["content"]), mcp_service.MAX_ARTIFACT_BYTES)
        self.assertEqual(packet["sha256"], __import__("hashlib").sha256(body.encode()).hexdigest())

    def test_index_with_targets_reads_a_changed_target_again_and_restarts_the_pass(self):
        """In the working run, a target changed since the snapshot is read again into it and the pass restarts
        (which analyzer runs again, only where its inputs moved, is the stage's: `IndexerStageTests` of the
        resolve-edges tests); an unchanged one rewrites nothing; a path outside the run's target, or a symbol, is
        refused. A published run takes no targets: its snapshot stays as it was published."""
        from daodan.core import engine_pass
        from daodan.core.snapshot_store import file_headers, open_snapshot
        child = mock.Mock(pid=4242)
        root = self.project / ".daodan/map"
        with mock.patch.object(engine_pass, "engine_command", return_value=["engine"]), \
                mock.patch.object(engine_pass, "_spawn_detached", return_value=child) as spawn, \
                mock.patch.object(engine_pass, "_process_alive", return_value=True), \
                mock.patch.object(engine_pass, "_terminate_tree"):
            self.create(engine=True)
            state = json.loads((self.run_dir / "state.json").read_text(encoding="utf-8"))
            (self.run_dir / "state.json").write_text(json.dumps({**state, "status": "complete"}), encoding="utf-8")
            (root / "runs.json").write_text(json.dumps({"schema": 2, "active": [], "latest_completed": "example"}),
                                            encoding="utf-8")
            published = (self.run_dir / "snapshot/manifest.sqlite").read_bytes()
            self.assertEqual(snapshot.refresh_working(root)["status"], "fresh")
            with self.assertRaisesRegex(ValueError, "working"):
                self.service.index("example", targets=["src/module.py"])
            manifest = root / "runs/working/snapshot/manifest.sqlite"
            written = manifest.stat().st_mtime_ns
            unchanged = self.service.index("working", targets=["src/module.py"])
            self.assertEqual(manifest.stat().st_mtime_ns, written)
            self.assertEqual(unchanged["targets"], [{"path": "src/module.py", "file": "module.py",
                                                     "language": "python", "state": unchanged["targets"][0]["state"]}])
            started = spawn.call_count
            self.module.write_text("LIMIT = 8\n\ndef selected():\n    return LIMIT\n", encoding="utf-8")
            changed = self.service.index("working", targets=["src/module.py"])
            self.assertGreater(spawn.call_count, started)
        with open_snapshot(manifest) as store:
            self.assertEqual(file_headers(store)["module.py"]["raw_hash"],
                             __import__("hashlib").sha256(self.module.read_bytes()).hexdigest())
        self.assertEqual((self.run_dir / "snapshot/manifest.sqlite").read_bytes(), published)
        self.assertEqual(changed["engine"]["action"], "started")
        self.assertEqual((changed["targets"][0]["file"], changed["targets"][0]["state"]), ("module.py", "running"))
        self.assertIn("snapshot_refreshed", [e["event"] for e in self.service.events("working")["events"]])
        (self.project / "other.py").write_text("x = 1\n", encoding="utf-8")
        for bad in (["other.py"], ["../outside.py"], ["src/module.py::selected"], "src/module.py", []):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.service.index("working", targets=bad)

    def test_create_run_builds_the_lexical_index_beside_the_snapshot(self):
        self.create()
        index = self.run_dir / "snapshot/retrieval.sqlite"
        self.assertTrue(index.exists())
        self.assertFalse(index.with_name("retrieval.sqlite.lock").exists())
        report = self.service.index("example", check=True)
        self.assertEqual((report["state"], report["action"], report["run_id"]), ("fresh", "none", "example"))
        self.assertEqual(report["documents"], 2)

    def test_search_ranks_trimmed_records_without_reading_the_tree(self):
        self.create()
        from daodan.core import retrieval
        with mock.patch.object(retrieval, "_verify_tree", side_effect=AssertionError("tree read")):
            result = self.service.search("example", "selected limit", limit=5)
        self.assertEqual((result["run_id"], result["index_state"]), ("example", "fresh"))
        self.assertEqual(result["results"][0]["entity_id"], "module.py::selected")
        self.assertEqual(set(result["results"][0]),
                         {"entity_id", "kind", "path", "start_line", "end_line", "signatures", "provenance", "score"})
        self.assertNotIn("binding", result)
        exact = self.service.search("example", "module.py::selected")
        self.assertIn("exact", exact["results"][0]["provenance"])
        anchored = self.service.search("example", "nothing", anchors=[{"path": "module.py", "line": 3}])
        self.assertEqual(anchored["results"][0]["entity_id"], "module.py::selected")
        for bad in ({"limit": 0}, {"limit": 101}, {"anchors": "x"}):
            with self.assertRaises(ValueError):
                self.service.search("example", "selected", **bad)

    def test_context_with_a_query_uses_the_built_index_and_reports_its_absence_as_a_gap(self):
        self.create()
        request = dict(self.context_request(), query="selected limit", anchors=[])
        recipient = {'id': 'host', 'available_tokens': 100000, 'reserve_tokens': 1000,
                     'max_chars': 100000, 'max_evaluations': 100, 'policy': 'ordered'}
        def gap_kinds(result):
            packet = json.loads(Path(result['path']).read_text(encoding='utf8'))
            return [gap.get('kind') for gap in packet.get('gaps', [])]
        with_index = self.service.context('example', request, recipient, out='context-with-index')
        self.assertNotIn('retrieval_missing', gap_kinds(with_index))
        (self.run_dir / "snapshot/retrieval.sqlite").unlink()
        without = self.service.context('example', request, recipient, out='context-without-index')
        self.assertIn('retrieval_missing', gap_kinds(without))

    def test_search_on_a_missing_or_stale_index_is_a_gap_and_index_repairs_it(self):
        self.create()
        index = self.run_dir / "snapshot/retrieval.sqlite"
        index.unlink()
        missing = self.service.search("example", "selected")
        self.assertEqual((missing["index_state"], missing["results"]), ("missing", []))
        self.assertTrue(missing["gaps"][0].startswith("retrieval_missing: "))
        self.assertIn("codebase_map_index(run_id='example')", missing["gaps"][0])
        checked = self.service.index("example", check=True)
        self.assertEqual((checked["state"], checked["action"]), ("missing", "reported"))
        self.assertFalse(index.exists())
        repaired = self.service.index("example")
        self.assertEqual((repaired["state"], repaired["action"], repaired["previous"]), ("fresh", "rebuilt", "missing"))
        self.assertEqual(self.service.search("example", "selected")["results"][0]["entity_id"], "module.py::selected")
        self.assertIn("index_refreshed", [e["event"] for e in self.service.events("example")["events"]])
        index.write_bytes(b"not a database")
        corrupt = self.service.search("example", "selected")
        self.assertEqual(corrupt["index_state"], "corrupt")
        self.assertEqual(corrupt["capabilities"]["fts5"], False)
        self.assertEqual(self.service.index("example")["previous"], "corrupt")
        lock = index.with_name("retrieval.sqlite.lock")
        lock.write_bytes(b"")
        index.unlink()
        self.assertEqual(self.service.index("example")["state"], "failed")
        broken = self.service.index("example", break_lock=True)
        self.assertEqual((broken["state"], broken["lock_broken"]), ("fresh", str(lock)))
        with self.assertRaises(ValueError):
            self.service.index("example", break_lock="yes")

    def test_create_run_keeps_the_run_when_the_index_fails(self):
        from daodan.core import retrieval
        with mock.patch.object(retrieval, "ensure_index",
                               return_value={"state": "failed", "reason": "SQLite FTS5 unavailable; use a Python runtime with FTS5"}):
            status = self.create()
        self.assertEqual(status["run_id"], "example")
        self.assertTrue(self.run_dir.is_dir())
        events = [e["event"] for e in self.service.events("example")["events"]]
        self.assertIn("index_failed", events)
        missing = self.service.search("example", "selected")
        self.assertEqual(missing["index_state"], "missing")
        self.assertEqual(self.service.index("example")["state"], "fresh")

    def test_outline_pattern_is_literal_not_a_regular_expression(self):
        self.create()
        self.assertTrue(self.service.outline("example", pattern="SELECTED|absent")["items"])
        self.assertFalse(self.service.outline("example", pattern="sel.cted")["items"])
        self.assertFalse(self.service.outline("example", pattern="(a+)+$")["items"])

    def test_runs_lists_a_damaged_run_without_hiding_the_others(self):
        self.create()
        damaged = self.project / ".daodan/map/runs/damaged"
        damaged.mkdir()
        (damaged / "state.json").write_text("{not json", encoding="utf-8")
        listed = {item["run_id"]: item for item in self.service.runs()["runs"]}
        self.assertTrue(listed["example"]["readable"])
        self.assertFalse(listed["damaged"]["readable"])
        self.assertIn("error", listed["damaged"])

    def test_service_state_writes_keep_concurrent_worker_fields(self):
        self.create()
        self.deliver(1)
        original = mcp_service._json

        def worker_writes_first(path):
            value = original(path)
            if path.name == "state.json" and not getattr(worker_writes_first, "done", False):
                worker_writes_first.done = True
                fresh = original(path)
                fresh["files_created"] = ["worker-note.md"]
                mcp_service._write(path, fresh)
            return value

        with mock.patch.object(mcp_service, "_json", worker_writes_first):
            self.service.checkpoint("example", 1, "phase_completed")
        state = json.loads((self.run_dir / "state.json").read_text())
        self.assertEqual(state["files_created"], ["worker-note.md"])
        self.assertIn(1, state["completed_phases"])

    def test_checkpoint_never_moves_progress_backwards(self):
        self.create()
        self.service.checkpoint("example", 3, "phase_started")
        result = self.service.checkpoint("example", 1, "phase_started")
        self.assertEqual(result["state"]["current_phase"], 3)

    def test_published_run_is_not_resumed_and_partial_run_is_not_published(self):
        self.create()
        self.deliver(1, 2, 3, 4, 5, 6, 7)
        self.service.stop("example", "Workers stopped")
        with self.assertRaisesRegex(ValueError, "in-progress"):
            self.service.publish("example")
        self.service.resume("example", phase=7)
        self.assertTrue(self.service.publish("example")["published"])
        with self.assertRaisesRegex(ValueError, "published run"):
            self.service.resume("example")

    def test_failed_preparation_leaves_no_run_directory(self):
        with mock.patch.object(mcp_service.snapshot, "update_registration", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.create()
        self.assertFalse(self.run_dir.exists())
        self.assertEqual(self.create()["state"]["run_id"], "example")

    def test_event_journal_is_bounded(self):
        self.create()
        with mock.patch.object(mcp_service, "MAX_EVENTS", 1):
            with self.assertRaisesRegex(ValueError, "event journal"):
                self.service.checkpoint("example", 1, "phase_started")

    def test_scope_and_status_report_the_bound_project(self):
        self.assertEqual(self.service.scope("src")["project_root"], self.project.as_posix())
        self.create()
        self.assertEqual(self.service.status("example")["project_root"], self.project.as_posix())

    def test_helpers_never_run_a_git_from_the_project_or_a_relative_path(self):
        from daodan.core import tree_scope
        fake = self.project / ("git.exe" if os.name == "nt" else "git")
        fake.write_text("planted", encoding="utf-8")
        with mock.patch.dict(os.environ, {"PATH": os.pathsep.join([".", str(self.project.name)])}):
            self.assertIsNone(tree_scope.git_executable())
        self.assertEqual(mcp_service.SCRIPT_DIR, SCRIPTS.resolve())

    def test_registry_lock_left_by_a_crashed_holder_does_not_block(self):
        self.create()
        (self.project / ".daodan/map/.registry.lock").write_text("stale", encoding="utf-8")
        self.service.stop("example", "Workers stopped")
        self.assertEqual(self.service.runs()["registry"]["active"], [])

    def test_foreign_manifest_and_state_bindings_are_refused_even_for_outline(self):
        # Explicit JSON compatibility remains an upstream-only supported format.
        self.create(format="json")
        path = self.run_dir / "snapshot/manifest.json"
        original = path.read_text()
        manifest = json.loads(original)
        manifest["root"] = self.project.parent.as_posix()
        path.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            self.service.outline("example")
        path.write_text(original)
        state = json.loads((self.run_dir / "state.json").read_text())
        state["target"] = "../outside"
        (self.run_dir / "state.json").write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            self.service.status("example")

    def test_a_source_link_is_never_read_and_an_artifact_link_is_refused(self):
        """A link in the project is outside the perimeter: the run is made, the link is named among what the walk
        left out, and what it points to is never read. A link where an artifact should be is refused."""
        outside = self.project / "outside.py"
        outside.write_text("raise RuntimeError('must not read')")
        linked = self.source / "linked.py"
        try:
            linked.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation unavailable")
        self.create()
        from daodan.core.snapshot_store import open_snapshot
        with open_snapshot(self.run_dir / "snapshot/manifest.sqlite") as store:
            paths = [row[0] for row in store.connection.execute("SELECT path FROM files")]
            scope = store["scope"]
        self.assertFalse(any(path.endswith("linked.py") for path in paths), paths)
        self.assertTrue(any(str(link).endswith("linked.py") for link in scope["skipped"]["links"]), scope)
        linked.unlink()
        (self.run_dir / "01-structure.md").symlink_to(outside)
        with self.assertRaises(ValueError):
            self.service.artifact("example", "01-structure.md")

    def test_the_stack_and_address_records_cannot_be_links(self):
        self.create()
        for name in ("stack.json", "address-sites.json"):
            record = self.run_dir / "snapshot" / name
            record.unlink(missing_ok=True)
            try:
                record.symlink_to(self.run_dir / "state.json")
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation unavailable")
            with self.assertRaises(ValueError):
                self.service.status("example")
            record.unlink()

    def test_windows_reparse_path_is_refused_without_symlink_privileges(self):
        original = Path.lstat
        def lstat(path, *args, **kwargs):
            info = original(path, *args, **kwargs)
            if path == self.source:
                return type("Reparse", (), {"st_mode": info.st_mode, "st_file_attributes": 0x400})()
            return info
        with mock.patch.object(Path, "lstat", lstat), self.assertRaises(ValueError):
            self.service.scope("src")

class CustomStoreTests(unittest.TestCase):
    STORE = ".app/codebase-map"

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="map-mcp-store-")
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name).resolve()
        self.source = self.project / "src"
        self.source.mkdir()
        self.module = self.source / "module.py"
        self.module.write_text("LIMIT = 7\n\ndef selected():\n    return LIMIT\n", encoding="utf-8")
        self.service = mcp_service.MapService(self.project, self.STORE)

    @property
    def store(self):
        return self.project / self.STORE

    @property
    def run_dir(self):
        return self.store / "runs/example"

    def deliver(self, *phases):
        for name in ("knowledge/navigation.md", "knowledge/documentation-leads.md",
                     *(snapshot.PHASE_FILES[phase - 1] for phase in phases)):
            path = self.run_dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Read and cited evidence\n", encoding="utf-8", newline="")

    def test_custom_store_runs_the_canonical_lifecycle_without_the_default_root(self):
        self.assertEqual(self.service.runs(), {"runs": [], "registry": None})
        self.assertFalse(self.store.exists())
        self.service.create_run("src", "example", engine=False)
        self.assertEqual(json.loads((self.store / snapshot.STORE_MARKER).read_text()),
                         {"schema": snapshot.STORE_SCHEMA, "store": self.STORE})
        self.assertEqual(self.service.status("example")["state"]["delivery"]["binding"]["project"],
                         self.project.as_posix())
        self.deliver(1, 2, 3, 4, 5, 6, 7)
        self.assertTrue(self.service.publish("example")["published"])
        self.assertTrue((self.store / "07-final-report.md").is_file())
        self.assertEqual(self.service.runs()["registry"]["latest_completed"], "example")
        self.assertFalse((self.project / ".daodan/map").exists())
        reopened = mcp_service.MapService(self.project, self.STORE)
        self.assertEqual(reopened.status("example")["state"]["status"], "complete")
        self.assertEqual(mcp_service.MapService(self.project).runs(), {"runs": [], "registry": None})

    def test_standalone_cli_binds_the_custom_store_through_its_marker(self):
        self.service.create_run("src", "example", engine=False)
        self.deliver(1)
        proc = subprocess.run([sys.executable, "-B", "-m", "daodan.core.snapshot", "check",
                               str(self.run_dir), "--json"], capture_output=True, text=True,
                              cwd=SCRIPTS.parents[1])
        self.assertEqual(json.loads(proc.stdout)["mode"], "classic", proc.stderr)
        _, root, _ = snapshot._run_context(self.run_dir)
        self.assertEqual(snapshot.store_project(root), self.project)

    def test_store_inside_an_occupied_dot_directory_and_bom_marker_bind_the_project(self):
        (self.project / ".app").mkdir()
        (self.project / ".app/settings.json").write_text("{}")
        self.service.create_run("src", "example", engine=False)
        marker = self.store / snapshot.STORE_MARKER
        marker.write_text(marker.read_text(encoding="utf-8"), encoding="utf-8-sig")
        _, root, _ = snapshot._run_context(self.run_dir)
        self.assertEqual(snapshot.store_project(root), self.project)
        self.deliver(1, 2, 3, 4, 5, 6, 7)
        proc = subprocess.run([sys.executable, "-B", "-m", "daodan.core.snapshot", "publish",
                               str(self.run_dir)], capture_output=True, text=True, cwd=SCRIPTS.parents[1])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((self.store / "07-final-report.md").is_file())
        self.assertTrue((self.project / ".app/settings.json").is_file())

    def test_unmarked_or_foreign_marked_store_is_refused(self):
        self.service.create_run("src", "example", engine=False)
        marker = self.store / snapshot.STORE_MARKER
        marker.write_text(json.dumps({"schema": snapshot.STORE_SCHEMA, "store": ".other/codebase-map"}))
        with self.assertRaises(ValueError):
            snapshot._run_context(self.run_dir)
        with self.assertRaisesRegex(ValueError, "another store"):
            self.service.status("example")
        marker.unlink()
        with self.assertRaises(ValueError):
            snapshot._run_context(self.run_dir)
        with self.assertRaisesRegex(ValueError, "without its marker"):
            self.service.status("example")
        occupied = self.project / ".occupied"
        occupied.mkdir()
        (occupied / "notes.txt").write_text("someone else's directory")
        with self.assertRaisesRegex(ValueError, "without its marker"):
            mcp_service.MapService(self.project, ".occupied").create_run("src", "example", engine=False)
        self.assertEqual(sorted(path.name for path in occupied.iterdir()), ["notes.txt"])

    def test_invalid_store_paths_are_refused_at_binding(self):
        for store in ("", ".", "..", "../outside", "app/map", "/abs", "C:/map", ".app\\map",
                      ".app/../map", ".app//map", ".daodan/map",
                      ".git/map", ".app/con", ".app/map.", ".app/ map", ".app/CONIN$",
                      ".app/com\u00b9", ".app/m?p", ".app/m\x01p", 7):
            with self.subTest(store=store), self.assertRaises(ValueError):
                mcp_service.MapService(self.project, store)

    def test_store_cannot_be_a_source_target(self):
        self.service.create_run("src", "example", engine=False)
        for target in (".app", ".APP/codebase-map", ".app/codebase-map/runs/example"):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "analysis output"):
                self.service.scope(target)
        self.assertFalse((self.project / ".daodan/map").exists())


if __name__ == "__main__":
    unittest.main()


class SystemMapServiceTests(unittest.TestCase):
    """codebase_map_flows answers for the system map: brief, map, about and levels."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from daodan.core import system_brief
        from test_codebase_map_system_map import TEST_MAP
        bench = Path(__file__).resolve().parents[1] / "tests/fixtures/benchmarks/flow-model"
        cls.temporary = tempfile.TemporaryDirectory(prefix="map-mcp-system-")
        project = Path(cls.temporary.name).resolve()
        shutil.copytree(bench / "app", project / "app")
        subprocess.run(["git", "init", "-q", str(project)], check=True, capture_output=True)
        cls.service = mcp_service.MapService(project)
        cls.service.create_run("app", "system", engine=False)
        cls.before_rules = cls.service.flows("system", brief=True)
        cls.candidate_page = cls.service.flows("system", entry_offset=0, limit=1)
        rules = json.loads((bench / "rules.json").read_text(encoding="utf-8"))["rules"]
        cls.service.flows("system", rules=[{**rule, "callee": "app/" + rule["callee"]} for rule in rules])

        def under_app(text):
            return text if text.startswith(("store:", "module:")) else "app/" + text
        cls.map = json.loads(json.dumps(TEST_MAP))
        for node in cls.map["nodes"]:
            node["members"] = [under_app(m) for m in node.get("members", [])]
            node["evidence"] = [under_app(e) for e in node.get("evidence", [])]
        for flow in cls.map["flows"]:
            for arrow in flow["arrows"]:
                if "cite" in arrow:
                    arrow["cite"] = "app/" + arrow["cite"]

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_brief_map_about_and_levels(self):
        from daodan.core import system_map
        self.assertEqual(self.before_rules["status"], "needs_rules")
        brief = self.service.flows("system", brief=True)
        self.assertEqual((brief["status"], brief["areas"]), ("ok", list(system_map.AREAS)))
        self.assertIn("store:db/payments", brief["brief"])
        self.assertIn("proved", brief["format"])
        report = self.service.flows("system", map=self.map)
        self.assertEqual([f["status"] for f in report["flows"]], ["incomplete", "accepted"])
        self.assertEqual((report["coverage"]["entries"]["in"], report["coverage"]["entries"]["of"]), (1, 6))
        about = self.service.flows("system", about="Pagare un ordine")
        self.assertIn("app/web/checkout.ts", about["files"])
        self.assertEqual([(a["from"], a["to"]) for a in about["flows"][0]["refused_arrows"]],
                         [("Badge pagamento", "API pagamenti")])
        people = self.service.flows("system", about="Pagare un ordine", levels=["persone"])
        self.assertEqual({n["name"] for n in people["nodes"]}, {"Cliente", "Checkout", "Badge pagamento"})
        self.assertEqual(self.service.flows("system", start="app/web/badge.ts::renderBadge", direction="to",
                                            level="dati")["status"], "ok")
        with self.assertRaisesRegex(ValueError, "'logico' ora si chiama 'moduli'"):
            self.service.flows("system", start="app/web/badge.ts::renderBadge", direction="to", level="logico")
        with self.assertRaisesRegex(ValueError, "'infrastruttura' ora si chiama 'fisico'"):
            self.service.flows("system", about="Pagare un ordine", levels=["infrastruttura"])

    def test_trace_counts_evidence_before_grouping_and_limit_without_promoting_a_possible_path(self):
        from daodan.core import flows, flow_evidence
        start = "client.ts::send"
        first = {"from": start, "to": "api.py::run", "type": "chiama", "origin": "statico", "site": "client.ts:1"}
        second = {**first, "from": first["to"], "to": "db.py::save", "site": "api.py:3"}
        links = {"edges": [first, second], "gaps": []}

        def page():
            return self.service._flow_page(flows.trace(links, start, "from"), "from", "codice", 1, None)

        result = page()
        self.assertTrue(result["complete"])
        self.assertEqual(len(result["edges"]), 1)
        self.assertEqual(result["evidence_summary"], {"steps": 2, "observed_steps": 0, "observed_requests": 0,
                                                       "uncertain_steps": 0, "gap_count": 0})
        second.update(grades=["confirmed", "observed"], route=["svc", "GET", "/x"])
        self.assertEqual(page()["evidence_summary"]["observed_requests"], 1)
        second.update(conflict=True, confidence="observed")
        result = page()
        self.assertFalse(result["complete"])
        self.assertEqual(result["evidence_summary"]["observed_steps"], 0)
        self.assertEqual(result["evidence_summary"]["uncertain_steps"], 1)
        self.assertEqual(result["gaps"][0]["kind"], "conflict")
        self.assertTrue(result["gaps"][0]["remedy"])
        first["confidence"] = "uncertain"
        self.assertNotIn(second["to"], page()["nodes"])
        truncated = flows.trace(links, start, "from", max_edges=0)
        self.assertEqual(flow_evidence.trace_gaps(truncated)[0]["site"], first["site"])
        links["undecided"] = [{"site": f"client.ts:{line}", "symbol": start, "reason": "call to go: undecided destination",
                               "candidates": ["db.py::save", "db.py::keep"]} for line in (2, 3)]
        result = page()
        self.assertEqual((len(result["gaps"]), result["evidence_summary"]["gap_count"]), (1, 3))
        first["confidence"] = "confirmed"
        links["undecided"] *= 2
        self.assertEqual(page()["gaps"][0]["kind"], "conflict")  # an open call never hides a divergence at the cut

    def test_trace_answers_one_flow_and_its_uncertain_alternatives_and_records_nothing(self):
        badge, snapshot_dir = "app/web/badge.ts::renderBadge", Path(self.temporary.name).resolve() / ".daodan/map/runs/system/snapshot"
        self.service.flows("system", start=badge, direction="to")  # the links are computed and kept before the listing
        before = {path.name: path.read_bytes() for path in snapshot_dir.iterdir() if path.is_file()}
        for direction, level in (("to", "dati"), ("from", "codice"), ("through", "codice")):
            with self.subTest(direction=direction, level=level):
                self.assertEqual(self.service.trace("system", badge, direction=direction, level=level),
                                 self.service.flows("system", start=badge, direction=direction, level=level))
        self.assertEqual(self.service.trace("system", badge, direction="to", limit=1)["edge_count"],
                         self.service.trace("system", badge, direction="to")["edge_count"])
        limited = self.service.trace("system", badge, direction="to", limit=1)
        self.assertEqual(len(limited["edges"]), 1)
        self.assertEqual(limited["evidence_summary"]["steps"], limited["edge_count"])
        self.assertGreaterEqual(limited["source_gap_count"], len(limited["source_gaps"]))
        asked = self.service.trace("system", badge, direction="to", uncertain=True)
        self.assertEqual((asked["status"], asked["schema"]), ("ok", "daodan/investigation/v1"))
        self.assertNotIn("complete", asked)
        self.assertTrue(asked["edges"])
        self.assertTrue(all("uncertain_steps" in edge for edge in asked["edges"]))
        self.assertEqual(len(self.service.trace("system", badge, direction="to", limit=1, uncertain=True)["edges"]), 1)
        with mock.patch("daodan.core.flows.cached_links", return_value={"edges": [], "undecided": [], "gaps": [
                {"site": f"app/web/badge.ts:{line}", "symbol": badge, "reason": "r"} for line in range(3)]}):
            cut = self.service.trace("system", badge, limit=2, uncertain=True)
        self.assertEqual((len(cut["gaps"]), cut["gap_count"]), (2, 3))
        for refused, options in (("from or to", {"direction": "through", "uncertain": True}),
                                 ("level codice", {"level": "dati", "uncertain": True}),
                                 ("from, to or through", {"direction": "around"}),
                                 ("'logico' ora si chiama 'moduli'", {"level": "logico"}),
                                 ("limit must be", {"limit": 0})):
            with self.subTest(refused=refused), self.assertRaisesRegex(ValueError, refused):
                self.service.trace("system", badge, **options)
        with self.assertRaisesRegex(ValueError, "start must be a node"):
            self.service.trace("system", " ")
        self.assertEqual({path.name: path.read_bytes() for path in snapshot_dir.iterdir() if path.is_file()}, before)

    def test_ast_candidates_are_inspectable_before_rules_and_do_not_count_as_covered_entries(self):
        from daodan.core import entries
        from unittest.mock import patch
        brief = self.before_rules["brief"]
        self.assertIn("entry points 0", brief)
        self.assertIn("## AST entry candidates", brief)
        self.assertIn("button#arg1", brief)
        self.assertIn("app/server/payments.py:16", brief)
        first = self.candidate_page
        self.assertEqual((first["next_offset"], first["candidates"][0]["status"]), (1, "candidate"))
        with patch.object(entries, "_syntax", side_effect=AssertionError("unnecessary AST rescan")):
            second = self.service.flows("system", entry_offset=1)
            self.assertEqual(self.service.flows("system", entry_offset=0, limit=1), first)
        rows = first["candidates"] + second["candidates"]
        self.assertEqual(len(rows), first["count"])
        self.assertIsNone(second["next_offset"])
        self.assertTrue(all({"reader", "shape", "site", "symbol", "status"} <= row.keys() for row in rows))
        self.assertTrue(all(row["reader"] != "residuo" for row in rows))

    def test_path_pages_and_shape_questions_are_bound_to_this_snapshot(self):
        from daodan.core import flows
        from unittest.mock import patch
        page = self.service.flows("system", trace_offset=0, limit=1)
        self.assertEqual(len(page["cards"]), 1)
        with patch.object(flows, "link_facts", side_effect=AssertionError("rebuilt links")):
            self.assertEqual(self.service.flows("system", trace_offset=0, limit=1), page)
        with self.assertRaisesRegex(ValueError, "one of"):
            self.service.flows("system", trace_offset=0, about="another request")
        asked = self.service.flows("system", shape_offset=0, limit=1)
        self.assertIn("allowed", asked)
        with self.assertRaisesRegex(ValueError, "question"):
            self.service.flows("system", shape_answers={"id": "old", "answers": {"1": "comando"}})

    def test_a_wrong_map_or_a_mix_of_questions_names_what_is_wrong(self):
        with self.assertRaisesRegex(ValueError, "type"):
            self.service.flows("system", map={**self.map, "nodes": [{**self.map["nodes"][1], "type": "pagina"}]})
        with self.assertRaisesRegex(ValueError, "one of"):
            self.service.flows("system", brief=True, about="Pagare un ordine")
        with self.assertRaisesRegex(ValueError, "levels"):
            self.service.flows("system", levels=["persone"])

    def test_flow_direction_and_wholly_refused_proposals_through_the_public_service(self):
        path = self.service.root / "runs/system/snapshot/system-map.json"
        if path.exists():
            self.addCleanup(path.write_bytes, path.read_bytes())
        else:
            self.addCleanup(path.unlink, missing_ok=True)
        name, area = "Recapito dei messaggi", "comunicazioni"
        a, b, c = "Mittente", "Bacheca", "Destinatario"
        nodes = [{"name": n, "type": "attore", "position": "unseen", "where": "external app"} for n in (a, b, c)]
        base = {"name": name, "nodes": [b, c, a], "area": area, "types": ["funzionale"]}

        def write(pairs, *, participants=None, site="app/web/checkout.ts:1", **contract):
            flow = {**base, **contract, "nodes": participants or base["nodes"],
                    "arrows": [{"from": start, "to": end, "kind": "attiva", "data": "messaggio", "cite": site}
                               for start, end in pairs]}
            return self.service.flows("system", map={"scope": [area], "areas": [{"name": area, "present": True}],
                                                      "nodes": nodes, "flows": [flow]})["flows"][0]

        def about():
            return self.service.flows("system", about=name)

        converge = [(a, b), (c, b)]
        with self.assertRaisesRegex(ValueError, "declare entries and effects together"):
            write(converge, entries=[a])
        with self.assertRaisesRegex(ValueError, "nodes of the flow"):
            write(converge, entries=[a], effects=["Altrove"])
        # No standing arrow: diagnostics survive a new service read, without admitting the nodes or flow.
        fail = write(converge, entries=[a, c], effects=[b], site="missing.ts:99")
        self.assertEqual(fail["status"], "refused")
        detail = about()
        self.assertEqual((detail["kind"], detail["flows"]), ("refused_flow", []))
        self.assertEqual(detail["refused_proposals"][0]["arrows"], fail["arrows"])
        self.assertEqual(self.service.system_map("system")["needs_review"]["refused_proposals"]["count"], 1)
        outside = self.service.flows("system", map={"scope": ["esercizio"], "remove": [name]})
        self.assertTrue(outside["not_removed"])
        self.assertEqual(about()["refused_proposals"], detail["refused_proposals"])
        self.assertFalse(self.service.flows("system", map={"scope": [area], "remove": [name]})["not_removed"])
        with self.assertRaisesRegex(ValueError, "no area, flow or node"):
            about()
        write(converge, entries=[a, c], effects=[b], site="missing.ts:99")

        partial = write(converge, entries=[a], effects=[c])
        self.assertEqual((partial["status"], partial["reachability"]), ("incomplete", "unproved"))
        self.assertIn("directed path", partial["reason"])
        self.assertNotIn("refused_proposals", about())
        direction = self.service.flows("system", about=name, levels=["persone"])
        self.assertEqual((direction["flow_status"], direction["reachability"], direction["entries"], direction["effects"]),
                         ("incomplete", "unproved", [a], [c]))
        for pairs, starts, ends in ((converge, [a, c], [b]), ([(a, b), (a, c)], [a], [b, c]),
                                   ([(a, b), (b, c), (c, b)], [a], [c])):
            with self.subTest(pairs=pairs):
                current = write(pairs, entries=starts, effects=ends)
                self.assertEqual((current["status"], about()["flows"][0]["reachability"]), ("accepted", "verified"))
        # Older clients retain explicit anchors on update, even when they omit the new fields.
        self.assertEqual(write(converge)["status"], "incomplete")
        self.assertEqual(write([(a, b)], participants=[a, b])["status"], "refused")
        self.assertEqual(write(converge, entries=[a, c], effects=[b])["status"], "accepted")
        failed_update = write(converge, site="missing.ts:98")
        retained = about()
        self.assertEqual(retained["flows"][0]["status"], "accepted")
        self.assertEqual(retained["refused_proposals"][0]["arrows"], failed_update["arrows"])
        self.assertEqual(self.service.flows("system", about=area)["refused_proposals"], retained["refused_proposals"])


def test_no_mcp_tool_answers_a_host_request_and_the_status_lists_them_by_tool(tmp_path, monkeypatch):
    """Only the app approves a host (`container-and-egress.md`, «Network egress with approval»): a client of MCP
    may be an agent that reads the analysed project. The status lists the requests; no tool takes an answer."""
    import asyncio
    import importlib.util
    import inspect
    from daodan.core import egress
    from test_codebase_map_reactive_server import _load_mcp_server  # the server, over a stub of `mcp` without it

    server = _load_mcp_server().create_server(tmp_path)
    if importlib.util.find_spec("mcp") is not None:
        from mcp import Client

        async def catalog():
            async with Client(server) as client:
                return [(tool.name, list(tool.input_schema.get("properties", {})))
                        for tool in (await client.list_tools()).tools]
        tools = asyncio.run(catalog())
    else:
        tools = [(name, list(inspect.signature(tool).parameters)) for name, tool in server._tools.items()]
    assert "codebase_map_status" in dict(tools)
    assert set(dict(tools)["codebase_map_security"]) - {"ctx"} == {"run_id"}
    for name, parameters in tools:
        words = " ".join([name, *parameters]).lower()
        assert not any(word in words for word in ("egress", "approv", "respond", "reply", "host")), name
    project = tmp_path / "project"
    (project / "src").mkdir(parents=True)
    (project / "src" / "a.py").write_text("A = 1\n", encoding="utf-8")
    service = mcp_service.MapService(project)
    service.create_run("src", "r1", engine=False)
    key = str(project.resolve())
    monkeypatch.setattr(egress, "project_of", lambda manifest: key)
    with egress.asking("gradle"):
        egress.collect(key, [{"host": "10.0.0.4", "port": "443"}], {"10.0.0.4": ["build.gradle"]})
    assert service.status("r1")["egress"] == [{"tool": "gradle", "project": key, "requests": [
        {"host": "10.0.0.4", "port": "443", "address": "10.0.0.4", "network": True, "declared_in": ["build.gradle"]}]}]
    # the status carries the one plan, the same `plan.current` gives, in place of the older `pipeline`
    from daodan.core.pipeline import plan as planning
    status = service.status("r1")
    assert status["plan"] == planning.current(service.root / "runs/r1/snapshot/manifest.sqlite")
    assert "pipeline" not in status


def test_the_assistant_s_command_from_mcp_is_proposto_and_no_tool_confirms_it(tmp_path, monkeypatch):
    """`codebase_map_set_command` keeps the assistant's command (`commands`, `proposto`): no parameter says who sets
    it, no tool confirms or removes it, and it never takes the place of the person's."""
    import asyncio
    import importlib.util
    import inspect
    from daodan.core import commands
    from daodan.core import egress
    from test_codebase_map_reactive_server import _load_mcp_server

    server = _load_mcp_server().create_server(tmp_path)
    if importlib.util.find_spec("mcp") is not None:
        from mcp import Client

        async def catalog():
            async with Client(server) as client:
                return {tool.name: sorted(tool.input_schema.get("properties", {}))
                        for tool in (await client.list_tools()).tools}
        tools = asyncio.run(catalog())
    else:
        tools = {name: sorted(set(inspect.signature(tool).parameters) - {"ctx"})
                 for name, tool in server._tools.items()}
    assert tools["codebase_map_set_command"] == ["argv", "kind", "port", "root", "run_id", "surface"]
    assert not any("confirm" in name or "remove" in name for name in tools)
    project = tmp_path / "project"
    (project / "src").mkdir(parents=True)
    (project / "src" / "a.py").write_text("A = 1\n", encoding="utf-8")
    service = mcp_service.MapService(project)
    service.create_run("src", "r1", engine=False)
    key = str(project.resolve())
    monkeypatch.setattr(egress, "project_of", lambda manifest: key)
    told = service.set_command("r1", "tests", "src", ["pytest", "-m", "integration"])
    assert [{key: value for key, value in row.items() if key != "stated_at"} for row in told["commands"]] == [
        {"kind": "tests", "root": "src", "argv": ["pytest", "-m", "integration"], "by": "assistant", "grade": "proposto",
         "runner": "pytest", "author": egress.person()}]
    assert not egress.project_file_of(key) and commands.HELD[key]["commands"]  # no project file: for this run alone
    from daodan.core import dynamic
    offered = service.root / "runs/r1/snapshot" / dynamic.RUNS / dynamic.OFFERED
    assert offered.is_file()  # the alternatives planned again with it, so the app lists it; nothing ran
    base = offered.with_name(dynamic.BASE)  # and the base plan beside them, which the proposal does not move
    assert dynamic.base_of(offered.parent.parent / "manifest.sqlite")["plan"] == []
    offered.unlink()
    base.unlink()
    assert service.offer("r1", check=True) == {"run_id": "r1", "offered": {}, "planned": False}
    assert service.offer("r1")["planned"] and offered.is_file() and base.is_file()
    with pytest.raises(ValueError, match="outside the project"):
        service.set_command("r1", "tests", "../other", ["pytest"])
    commands.set(key, {"kind": "tests", "root": "src", "argv": ["pytest"]}, "user")
    with pytest.raises(ValueError, match="does not replace"):
        service.set_command("r1", "tests", "src", ["pytest", "-x"])
    assert [row["by"] for row in commands.listed(key)] == ["user"]
