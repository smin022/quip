"""report tests - project id resolution must never fall back to a built-in project."""
import os
import unittest
from unittest import mock

from vis.modules import report


class TestProjectId(unittest.TestCase):
    ENV = "QUIP_PROJECT_ID"

    def test_unset_env_resolves_unknown(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertNotIn(self.ENV, os.environ)
            self.assertEqual(report.resolve_project_id(), "unknown")

    def test_empty_env_resolves_unknown(self):
        with mock.patch.dict(os.environ, {self.ENV: ""}):
            self.assertEqual(report.resolve_project_id(), "unknown")

    def test_env_value_is_used_verbatim(self):
        with mock.patch.dict(os.environ, {self.ENV: "proj_test_value"}):
            self.assertEqual(report.resolve_project_id(), "proj_test_value")

    def test_gate_payload_carries_resolved_id_not_a_literal(self):
        with mock.patch.dict(os.environ, {self.ENV: "proj_test_value"}):
            p = report.gate_payload("test-host", {}, {}, {}, {}, "evt-1")
        self.assertEqual(p["project_id"], "proj_test_value")

    def test_gate_payload_falls_to_unknown_without_env(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            p = report.gate_payload("test-host", {}, {}, {}, {}, "evt-1")
        self.assertEqual(p["project_id"], "unknown")


if __name__ == "__main__":
    unittest.main()
