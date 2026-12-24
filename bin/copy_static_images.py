#!/usr/bin/env python3
"""Copy the site's images to the old /static/ addresses, once (PPY-f1df00, the 6.x move).

The old host served each image at ``/static/<hash>/<hash>/<name>`` and web/legacy-redirect-rules.json says where the same image lives now
(``/assets/...``). The edge function is a CloudFront Function with a 10 KB code limit and redirect rules for 106 images do not fit in it, so the
bucket gets a copy of each image at its old key instead, written by this script and not by Papyrus. Each copy is marked with the S3 object metadata
``papyrus-inputs: forwarding-page`` (docs/story-public-ids.md), which is what keeps a whole-site reconcile from deleting it as an orphan.

    python3 bin/copy_static_images.py --bucket BUCKET            # dry run: lists what it would copy, writes nothing
    python3 bin/copy_static_images.py --bucket BUCKET --apply    # copy, with the papyrus-production AWS profile in the environment

Nothing is overwritten: an old key that already exists is left alone and reported, a missing source image is reported and skipped. The copy is made
inside S3 (CopyObject), so nothing is downloaded.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import unquote

WEB = Path(__file__).resolve().parent.parent / "web"
FORWARDING_INPUTS = "forwarding-page"


def image_copies(legacy: list[dict]) -> dict[str, str]:
    """{old key: current key} for every exact 301 rule from /static/ to /assets/."""
    copies = {}
    for rule in legacy:
        source, target = rule["source"], rule["target"]
        if rule["status"] == "301" and "<" not in source and source.startswith("/static/") and target.startswith("/assets/"):
            copies[unquote(source).lstrip("/")] = unquote(target).lstrip("/")
    return copies


def exists(client, bucket: str, key: str) -> dict | None:
    try:
        return client.head_object(Bucket=bucket, Key=key)
    except client.exceptions.ClientError as error:
        if error.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return None
        raise


def run(client, bucket: str, copies: dict[str, str], *, apply: bool, out=sys.stdout) -> dict[str, int]:
    counts = {"copy": 0, "exists": 0, "missing": 0}
    for old_key, current_key in sorted(copies.items()):
        if exists(client, bucket, old_key) is not None:
            counts["exists"] += 1
            print(f"exists\t{old_key}\tleft alone", file=out)
            continue
        source = exists(client, bucket, current_key)
        if source is None:
            counts["missing"] += 1
            print(f"missing\t{old_key}\tno image at {current_key}", file=out)
            continue
        counts["copy"] += 1
        print(f"{'copy' if apply else 'would copy'}\t{old_key}\t{current_key}\t{source.get('ContentLength', 0)} bytes", file=out)
        if apply:
            arguments = dict(
                Bucket=bucket, Key=old_key, CopySource={"Bucket": bucket, "Key": current_key}, MetadataDirective="REPLACE",
                ContentType=source["ContentType"], Metadata={"papyrus-inputs": FORWARDING_INPUTS},
            )
            if source.get("CacheControl"):
                arguments["CacheControl"] = source["CacheControl"]
            client.copy_object(**arguments)
    print(f"{'copied' if apply else 'would copy'} {counts['copy']}, already there {counts['exists']}, source missing {counts['missing']}", file=out)
    return counts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bucket", required=True, help="the site bucket of anth.us")
    parser.add_argument("--apply", action="store_true", help="write the copies (default: dry run)")
    arguments = parser.parse_args(argv)
    import boto3

    legacy = json.loads((WEB / "legacy-redirect-rules.json").read_text(encoding="utf-8"))
    run(boto3.client("s3"), arguments.bucket, image_copies(legacy), apply=arguments.apply)
    return 0


if __name__ == "__main__":
    sys.exit(main())
