"""Routing and package checks. No account, model request, or paid API required."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MARKET = ".agents/plugins/marketplace.json"
ENTRY = "skills/feasibility-audit/SKILL.md"
PLUGIN_ID = "consult@feasibility-auditor"


class ConsultPlugin(unittest.TestCase):
    def test_marketplace_registers_only_consult(self):
        catalog = json.loads((ROOT / MARKET).read_text(encoding="utf-8"))
        plugin, = catalog["plugins"]
        self.assertEqual(f"{plugin['name']}@{catalog['name']}", PLUGIN_ID)
        self.assertEqual(plugin["source"], {"source": "local", "path": "./"})
        self.assertEqual(plugin["policy"]["installation"], "AVAILABLE")
        manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], plugin["name"])

    def test_alias_resolves_one_canonical_auditor(self):
        routes = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(routes, [ROOT / ENTRY])
        entry = routes[0].read_text(encoding="utf-8")
        self.assertIn("name: feasibility-audit\n", entry)
        self.assertIn("@consult", entry)
        link, = re.findall(r"\]\(([^)]+SKILL\.md)\)", entry)
        self.assertEqual((routes[0].parent / link).resolve(), ROOT / "SKILL.md")
        self.assertIn("name: idea-friction-feasibility-auditor\n",
                      (ROOT / "SKILL.md").read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI not installed")
    def test_install_into_clean_codex_home(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory).resolve()
            home, source = tmp / "home", tmp / "package"
            (home / ".codex").mkdir(parents=True)
            for item in (MARKET, "plugin.json", ENTRY, "SKILL.md",
                         "agents/openai.yaml", "references/domain-modules.md",
                         "references/examples.md"):
                (source / item).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / item, source / item)
            env = dict(os.environ, HOME=str(home), CODEX_HOME=str(home / ".codex"))

            def plugin(*args):
                result = subprocess.run(
                    ["codex", "plugin", *args, "--json"], cwd=tmp, env=env,
                    check=True, stdout=subprocess.PIPE, text=True, timeout=30)
                return json.loads(result.stdout)

            plugin("marketplace", "add", str(source))
            installed = plugin("add", PLUGIN_ID)
            self.assertEqual(installed["pluginId"], PLUGIN_ID)
            location = Path(installed["installedPath"])
            self.assertIn(home, location.resolve().parents)
            for path in (ENTRY, "SKILL.md", "references/domain-modules.md",
                         "references/examples.md"):
                self.assertEqual((location / path).read_bytes(), (ROOT / path).read_bytes())


if __name__ == "__main__":
    unittest.main()
