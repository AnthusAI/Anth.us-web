"""The Amplify build runs the steps every Papyrus site runs, at the version the site pins (the 5.130 contract).

Papyrus generates the build spec (`npx papyrus-infra print-buildspec --site infra/site.json --app cms-production`). The backend phase keeps this
site's owning-app guard first and is otherwise the generated one; regenerate it at every Papyrus bump.

Gherkin (observable behaviour; the executable checks are below):

  Scenario: The build registers procedures, applies agents and reconciles schedules after the backend deploys
    Then "amplify.yml" runs these commands in order
      | npx papyrus-infra backend-deploy                         |
      | python -m papyrus.site_build seed-required                |
      | python -m papyrus.site_build apply-definitions            |
      | python -m papyrus.site_build sync-schedules --brand anth-us |
      | python -m papyrus.site_build write-listeners              |

  Scenario: The build updates the edge stack with the redirect rules of web/projection.json
    Then "amplify.yml" renders the edge template and runs bin/deploy_edge.py right after the backend deploy
    And the stack keeps the parameters it already has, and the build log shows the change set, or "no changes"

  Scenario: A change set that would replace or remove a resource is left alone
    Given a preview change set that replaces the distribution or removes a function
    Then the stack is not updated, the build prints a warning with the changes, and the site deploy goes on

  Scenario: The build installs the Papyrus CLI at the version the site pins
    Then the CLI version in "amplify.yml" equals "papyrusVersion" in "infra/site.json"

  Scenario: The hosted connector treats the site's References as one publication's
    Given the site serves one publication: every Reference shares one corpus and no tenant rows exist
    Then "cms.mcp.referenceSingleTenant" is true in "infra/site.json", so the connector can approve, reject and rate References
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
            "python -m papyrus.site_build seed-required",
            "python -m papyrus.site_build apply-definitions",
            f"python -m papyrus.site_build sync-schedules --brand {self.site['brand']}",
            "python -m papyrus.site_build write-listeners",
        ):
            following = [index for index, line in enumerate(lines) if index > position and wanted in line]
            self.assertTrue(following, f"no command containing {wanted!r} after position {position}")
            position = following[0]

    def test_the_edge_stack_is_updated_from_the_rendered_template(self):
        lines = [line.strip()[2:] for line in self.spec.splitlines() if line.strip().startswith("- ")]
        deploy = next(index for index, line in enumerate(lines) if line.startswith("npx papyrus-infra backend-deploy"))
        self.assertTrue(lines[deploy + 1].startswith("python3 bin/render_edge_template.py"))
        self.assertTrue(lines[deploy + 2].startswith("python3 bin/deploy_edge.py"))

    def test_the_edge_deploy_keeps_the_stacks_parameters(self):
        import sys

        sys.path.insert(0, str(REPOSITORY / "bin"))
        import deploy_edge

        existing = {name: f"value-of-{name}" for name in deploy_edge.PARAMETERS}
        arguments = deploy_edge.command(Path("edge.yaml"), existing)
        self.assertEqual(arguments, ["npx", "papyrus-infra", "deploy-edge", "--stack", "papyrus-edge-anth-us", "--template", "edge.yaml"])
        with self.assertRaises(SystemExit):
            deploy_edge.command(Path("edge.yaml"), {})

    def test_a_change_set_that_replaces_or_removes_is_not_run(self):
        import sys

        sys.path.insert(0, str(REPOSITORY / "bin"))
        import deploy_edge

        modify = {"ResourceChange": {"Action": "Modify", "LogicalResourceId": "ViewerRequestFunction", "Replacement": "False"}}
        replace = {"ResourceChange": {"Action": "Modify", "LogicalResourceId": "Distribution", "Replacement": "True"}}
        remove = {"ResourceChange": {"Action": "Remove", "LogicalResourceId": "ViewerResponseFunction"}}
        self.assertEqual(deploy_edge.risky_changes([modify]), [])
        self.assertEqual(len(deploy_edge.risky_changes([modify, replace, remove])), 2)

    def test_the_cli_version_is_the_pinned_version(self):
        self.assertIn(f'"papyrus-newsroom[markus]=={self.site["papyrusVersion"]}"', self.spec)

    def test_the_connector_treats_references_as_one_publication(self):
        self.assertIs(self.site["cms"]["mcp"]["referenceSingleTenant"], True)

    def test_the_owning_app_guard_runs_first(self):
        commands = [line.strip()[2:] for line in self.spec.splitlines() if line.strip().startswith("- ")]
        self.assertTrue(commands[0].startswith('test "$AWS_APP_ID" = '))


if __name__ == "__main__":
    unittest.main()
