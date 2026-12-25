#!/usr/bin/env python3
"""Update the edge stack ``papyrus-edge-anth-us`` from the template this repository renders.

The stack's parameters (certificate, aliases, site bucket, redirects key-value store) are the ones it already has: they are read from the stack, so none is
written into this repository. ``papyrus-infra deploy-edge`` makes a change set, prints its changes in the build log, executes it, and says "no changes"
when the template did not change. Outside an Amplify build, or on a branch other than main, it does nothing.

Before that, a preview change set is made and read. If it would replace or remove any resource, nothing is changed: the build prints a warning with
what it would have done and carries on, so the site still deploys and the edge stays as it is. Only modifications go through.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

STACK = "papyrus-edge-anth-us"
PARAMETERS = ("CertificateArn", "Aliases", "SiteBucketDomainName", "RedirectsKeyValueStoreArn")
REPOSITORY = Path(__file__).resolve().parent.parent


def stack_parameters(run=subprocess.run):
    answer = run(["aws", "cloudformation", "describe-stacks", "--stack-name", STACK, "--query", "Stacks[0].Parameters", "--output", "json"],
                 check=True, capture_output=True, text=True).stdout
    return {item["ParameterKey"]: item["ParameterValue"] for item in json.loads(answer)}


def command(template, existing):
    missing = [name for name in PARAMETERS if name not in existing]
    if missing:
        raise SystemExit(f"the stack {STACK} has no parameter {', '.join(missing)}")
    arguments = ["npx", "papyrus-infra", "deploy-edge", "--stack", STACK, "--template", str(template)]
    return arguments   # no --parameter: deploy-edge keeps the stack's own value (UsePreviousValue) for each one, which also keeps a comma list such as Aliases whole


def risky_changes(changes):
    """The changes of a change set that are not a plain modification in place."""
    risky = []
    for change in changes:
        resource = change.get("ResourceChange", {})
        if resource.get("Action") != "Modify" or resource.get("Replacement") not in (None, "False"):
            risky.append(f"{resource.get('Action')} {resource.get('LogicalResourceId')} (replacement: {resource.get('Replacement')})")
    return risky


def preview(template, existing, run=subprocess.run):
    """The changes the template would make to the stack, from a change set that is made, read and deleted, never executed."""
    name = f"papyrus-preview-{int(time.time())}"
    base = ["aws", "cloudformation"]
    arguments = ["--stack-name", STACK, "--change-set-name", name]
    run(base + ["create-change-set", *arguments, "--change-set-type", "UPDATE", "--template-body", f"file://{template}", "--capabilities", "CAPABILITY_NAMED_IAM",
                "--parameters", json.dumps([{"ParameterKey": key, "ParameterValue": existing[key]} for key in PARAMETERS])], check=True, capture_output=True, text=True)
    try:
        run(base + ["wait", "change-set-create-complete", *arguments], capture_output=True, text=True)
        described = json.loads(run(base + ["describe-change-set", *arguments, "--output", "json"], check=True, capture_output=True, text=True).stdout)
        return described.get("Status"), described.get("StatusReason"), described.get("Changes") or []
    finally:
        run(base + ["delete-change-set", *arguments], capture_output=True, text=True)


def main():
    template = Path(sys.argv[1]) if len(sys.argv) > 1 else REPOSITORY / ".edge-template.yaml"
    existing = stack_parameters()
    try:
        status, reason, changes = preview(template.resolve(), existing)
    except subprocess.CalledProcessError as error:
        print(f"deploy_edge: WARNING: the edge stack {STACK} was NOT updated, because its change set could not be previewed: {(error.stderr or error).__str__().strip()}. "
              "The site deploy goes on.")
        return 0
    if status == "FAILED":
        print(f"deploy_edge: the template makes no changes to {STACK} ({reason}); nothing to do")
        return 0
    risky = risky_changes(changes)
    if risky:
        print(f"deploy_edge: WARNING: the edge stack {STACK} was NOT updated, because the change set would not only modify it: {'; '.join(risky)}. "
              "Review the change set and run it by hand. The site deploy goes on.")
        return 0
    return subprocess.run(command(template, existing), cwd=REPOSITORY).returncode


if __name__ == "__main__":
    sys.exit(main())
