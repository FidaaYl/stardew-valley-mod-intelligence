# -*- coding: utf-8 -*-
"""Unit and integration tests for the Desktop GUI Bridge, UI Server, and Data Models."""
import unittest
import json
import urllib.request
from pathlib import Path

from stardew_mod_intel.ui.bridge import DesktopBridge
from stardew_mod_intel.ui.server import LocalUIServer

class TestDesktopGUI(unittest.TestCase):
    def setUp(self):
        self.bridge = DesktopBridge()
        self.fixtures_dir = Path("D:/stardew-valley-mod-intelligence/fixtures/mock_mods")
        self.clean_mod = self.fixtures_dir / "mock_cp_furniture"

    def test_desktop_bridge_dashboard_data(self):
        """Verify dashboard summary metrics, setup health, and active profile."""
        data = self.bridge.get_dashboard_data()
        self.assertIn("health_score", data)
        self.assertGreaterEqual(data["health_score"], 90.0)
        self.assertEqual(data["health_verdict"], "GOOD")
        self.assertEqual(data["game_version"], "1.6.14")
        self.assertEqual(data["smapi_version"], "4.1.8")
        self.assertGreaterEqual(data["total_mods"], 200)
        self.assertTrue(len(data["recent_changes"]) >= 1)

    def test_desktop_bridge_mods_library(self):
        """Verify mod library retrieval with categories, roles, and compatibility."""
        mods = self.bridge.get_mods_library()
        self.assertTrue(len(mods) >= 5)

        first = mods[0]
        self.assertIn("id", first)
        self.assertIn("name", first)
        self.assertIn("author", first)
        self.assertIn("mechanism", first)
        self.assertIn("role", first)
        self.assertIn("enabled", first)
        self.assertIn("compatibility", first)

    def test_desktop_bridge_mod_details_12_sections(self):
        """Verify rich 12-section metadata card structure for progressive disclosure."""
        details = self.bridge.get_mod_details("DaisyNiko.RusticFurniture")
        self.assertEqual(details["id"], "DaisyNiko.RusticFurniture")
        self.assertIn("compatibility", details)
        self.assertIn("dependencies", details)
        self.assertIn("what_it_changes", details)
        self.assertIn("assets", details)
        self.assertIn("conflicts", details)
        self.assertIn("configuration", details)
        self.assertIn("installation", details)
        self.assertIn("tests", details)
        self.assertIn("visual_results", details)
        self.assertIn("documentation", details)
        self.assertIn("history", details)

    def test_desktop_bridge_install_preview(self):
        """Verify interactive installation preview and risk assessment."""
        preview = self.bridge.install_preview(str(self.clean_mod))
        self.assertEqual(preview["status"], "PREVIEW")
        self.assertGreaterEqual(preview["files_affected"], 1)
        self.assertIn("risk", preview)
        self.assertTrue(len(preview["dependencies"]) >= 1)

    def test_desktop_bridge_conflicts(self):
        """Verify prioritized multi-tier conflict cards with evidence and actions."""
        conflicts = self.bridge.get_conflicts()
        self.assertTrue(len(conflicts) >= 2)

        crit = [c for c in conflicts if c["severity"] == "CRITICAL"]
        self.assertTrue(len(crit) >= 1)
        self.assertIn("evidence", crit[0])
        self.assertIn("solutions", crit[0])

    def test_desktop_bridge_profiles_and_switch(self):
        """Verify profile retrieval and virtual hardlink profile switching."""
        profiles = self.bridge.get_profiles()
        self.assertTrue(len(profiles) >= 3)

        res = self.bridge.switch_profile("prof_cozy")
        self.assertEqual(res["status"], "SUCCESS")
        self.assertIn("elapsed_ms", res)

    def test_desktop_bridge_ai_assistant(self):
        """Verify conversational AI assistant grounded responses."""
        res = self.bridge.ask_assistant("Why is my farmhouse broken?")
        self.assertIn("answer", res)
        self.assertTrue(len(res["statements"]) >= 1)
        # Check epistemic truth tagging
        levels = [s["level"] for s in res["statements"]]
        self.assertTrue(any(l in ("KNOWN", "INFERRED") for l in levels))

    def test_ui_server_and_static_assets(self):
        """Verify embedded local HTTP server serves static assets and handles RPC."""
        server = LocalUIServer(port=8799, bridge=self.bridge)
        url = server.start()
        try:
            # 1. Fetch HTML index
            req = urllib.request.urlopen(f"{url}/index.html")
            self.assertEqual(req.status, 200)
            html_text = req.read().decode("utf-8")
            self.assertIn("Stardew Mod Intelligence", html_text)

            # 2. Fetch CSS
            req_css = urllib.request.urlopen(f"{url}/css/design_system.css")
            self.assertEqual(req_css.status, 200)
            self.assertIn("--accent-emerald", req_css.read().decode("utf-8"))

            # 3. Fetch JS
            req_js = urllib.request.urlopen(f"{url}/js/app.js")
            self.assertEqual(req_js.status, 200)

            # 4. POST RPC /api/get_dashboard_data
            rpc_req = urllib.request.Request(
                f"{url}/api/get_dashboard_data",
                data=json.dumps({"args": []}).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            rpc_resp = urllib.request.urlopen(rpc_req)
            self.assertEqual(rpc_resp.status, 200)
            data = json.loads(rpc_resp.read().decode("utf-8"))
            self.assertEqual(data["status"], "OK")
            self.assertEqual(data["result"]["game_version"], "1.6.14")
        finally:
            server.stop()
