"""Offline reference deployment tests using only the Python standard library."""
import argparse
import base64
import importlib.util
import json
import pathlib
import unittest
from unittest.mock import patch


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("fabric_env", ROOT / "scripts" / "fabric_env.py")
fabric_env = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fabric_env)


class ReferenceDeploymentTests(unittest.TestCase):
    def args(self, **overrides):
        values = dict(reference_dir=str(fabric_env.REFERENCE_DIR), no_run=False, load_date="2026-11-13")
        values.update(overrides)
        return argparse.Namespace(**values)

    def test_child_before_master_and_requested_date(self):
        with patch.object(fabric_env, "deploy") as deploy, patch.object(fabric_env, "run_pipeline") as run:
            fabric_env.deploy_reference(self.args())
        self.assertEqual(
            [pathlib.Path(call.args[0].path).name for call in deploy.call_args_list],
            [name + ".DataPipeline" for name in fabric_env.REFERENCE_PIPELINES],
        )
        self.assertEqual(run.call_args.args[0].name, "pl_bronze_sap_master")
        self.assertEqual(run.call_args.args[0].param, ["p_load_date=2026-11-13"])

    def test_no_run_does_not_execute_pipeline(self):
        with patch.object(fabric_env, "deploy") as deploy, patch.object(fabric_env, "run_pipeline") as run:
            fabric_env.deploy_reference(self.args(no_run=True))
        self.assertEqual(deploy.call_count, 2)
        run.assert_not_called()

    def test_missing_asset_fails_before_any_deployment(self):
        original = pathlib.Path.is_file

        def exists(path):
            if path.parent.name == "pl_bronze_sap_master.DataPipeline":
                return False
            return original(path)

        with patch.object(pathlib.Path, "is_file", exists), patch.object(fabric_env, "deploy") as deploy:
            with self.assertRaisesRegex(SystemExit, "Reference file not found"):
                fabric_env.deploy_reference(self.args())
        deploy.assert_not_called()

    def test_parser_defaults_are_local_and_absolute(self):
        with patch("sys.argv", ["fabric_env.py", "deploy-reference"]), \
                patch.object(fabric_env, "deploy_reference") as deploy:
            fabric_env.main()
        args = deploy.call_args.args[0]
        self.assertEqual(pathlib.Path(args.reference_dir), ROOT / "reference-pipelines")
        self.assertTrue(pathlib.Path(args.reference_dir).is_absolute())
        self.assertEqual(args.load_date, "2026-11-12")
        self.assertFalse(args.no_run)

    def test_parser_accepts_local_override(self):
        with patch("sys.argv", ["fabric_env.py", "deploy-reference", "--reference-dir", "custom",
                                "--no-run", "--load-date", "2026-11-14"]), \
                patch.object(fabric_env, "deploy_reference") as deploy:
            fabric_env.main()
        args = deploy.call_args.args[0]
        self.assertEqual(args.reference_dir, "custom")
        self.assertEqual(args.load_date, "2026-11-14")
        self.assertTrue(args.no_run)

    def test_real_assets_resolve_tokens_without_git_or_cloud(self):
        env = {
            "workspace": {"id": "workspace-id"},
            "lakehouse": {"id": "lakehouse-id"},
            "warehouse": {"id": "warehouse-id", "connectionString": "warehouse.example"},
        }
        created = {}
        payloads = []
        original = {p: p.read_bytes() for p in fabric_env.REFERENCE_DIR.rglob("*") if p.is_file()}

        def find(_workspace, name, _item_type=None):
            return created.get(name)

        def post(_method, _path, body):
            name = body["displayName"]
            created[name] = {"id": name + "-id"}
            content = base64.b64decode(body["definition"]["parts"][0]["payload"]).decode()
            self.assertNotIn("{{", content)
            payloads.append(json.loads(content))
            return created[name]

        with patch.object(fabric_env, "load_env", return_value=env), \
                patch.object(fabric_env, "find_item", side_effect=find), \
                patch.object(fabric_env, "fabric", side_effect=post), \
                patch.object(fabric_env.subprocess, "run", side_effect=AssertionError("No subprocess expected")), \
                patch.object(fabric_env, "run_pipeline") as run:
            fabric_env.deploy_reference(self.args(no_run=True))
        self.assertEqual(list(created), fabric_env.REFERENCE_PIPELINES)
        self.assertEqual(len(payloads), 2)
        self.assertIn("pl_bronze_sap_child-id", json.dumps(payloads[1]))
        self.assertEqual(original, {p: p.read_bytes() for p in original})
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
