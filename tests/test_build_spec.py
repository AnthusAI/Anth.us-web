"""The Amplify build runs the steps every Papyrus site runs, at the version the site pins (the 5.130 contract).

Papyrus generates the build spec (`npx papyrus-infra print-buildspec --site infra/site.json --app cms-production`). The backend phase keeps this
site's owning-app guard first and is otherwise the generated one; regenerate it at every Papyrus bump.

Gherkin (observable behaviour; the executable checks are below):

  Scenario: The build registers procedures, applies agents and reconciles schedules after the backend deploys
    Then "amplify.yml" runs these commands in order
      | npx papyrus-infra backend-deploy       |
      | papyrus procedures seed-required       |
      | papyrus agents apply                   |
      | papyrus agents schedules --site anth-us |

  Scenario: The build installs the Papyrus CLI at the version the site pins
    Then the CLI version in "amplify.yml" equals "papyrusVersion" in "infra/site.json"
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parent.parent


class BuildSpecTest(unittest.TestCase):
    def setUp(self):
        self.spec = (REPOSITORY / "amplify.yml").read_text(encoding="utf-8")
        self.site = json.loads((REPOSITORY / "infra" / "site.json").read_text(encoding="utf-8"))

    def test_the_backend_steps_run_in_order(self):
        lines = [line.strip()[2:] for line in self.spec.splitlines() if line.strip().startswith("- ")]
        position = -1
        for wanted in (
            "npx papyrus-infra backend-deploy",
            "papyrus procedures seed-required",
            "papyrus agents apply",
            f"papyrus agents schedules --site {self.site['brand']}",
        ):
            following = [index for index, line in enumerate(lines) if index > position and wanted in line]
            self.assertTrue(following, f"no command containing {wanted!r} after position {position}")
            position = following[0]

    def test_the_cli_version_is_the_pinned_version(self):
        self.assertIn(f'"papyrus-newsroom[markus]=={self.site["papyrusVersion"]}"', self.spec)

    def test_the_owning_app_guard_runs_first(self):
        commands = [line.strip()[2:] for line in self.spec.splitlines() if line.strip().startswith("- ")]
        self.assertTrue(commands[0].startswith('test "$AWS_APP_ID" = '))


if __name__ == "__main__":
    unittest.main()
