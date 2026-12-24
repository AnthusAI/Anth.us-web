#!/usr/bin/env python3
"""Update the edge stack ``papyrus-edge-anth-us`` from the template this repository renders.

The stack's parameters (certificate, aliases, site bucket, redirects key-value store) are the ones it already has: they are read from the stack, so none is
written into this repository. ``papyrus-infra deploy-edge`` makes a change set, prints its changes in the build log, executes it, and says "no changes"
when the template did not change. Outside an Amplify build, or on a branch other than main, it does nothing.
"""

import json
import subprocess
import sys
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
    for name in PARAMETERS:
        arguments += ["--parameter", f"{name}={existing[name]}"]
    return arguments


def main():
    template = Path(sys.argv[1]) if len(sys.argv) > 1 else REPOSITORY / ".edge-template.yaml"
    return subprocess.run(command(template, stack_parameters()), cwd=REPOSITORY).returncode


if __name__ == "__main__":
    sys.exit(main())
