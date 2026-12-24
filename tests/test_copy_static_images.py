"""The one-time copy of the images to their old /static/ addresses (bin/copy_static_images.py)."""
import io
import json
import sys
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY / "bin"))

import copy_static_images as copying  # noqa: E402


class FakeS3:
    class exceptions:  # noqa: N801
        class ClientError(Exception):
            def __init__(self, code):
                self.response = {"Error": {"Code": code}}

    def __init__(self, objects):
        self.objects = dict(objects)
        self.copied = []

    def head_object(self, Bucket, Key):
        if Key not in self.objects:
            raise self.exceptions.ClientError("404")
        return self.objects[Key]

    def copy_object(self, **arguments):
        self.copied.append(arguments)
        self.objects[arguments["Key"]] = {"ContentLength": 1, "ContentType": arguments["ContentType"]}


def image(size=10):
    return {"ContentLength": size, "ContentType": "image/png", "CacheControl": "public, max-age=31536000"}


class StaticImageCopies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.legacy = json.loads((copying.WEB / "legacy-redirect-rules.json").read_text(encoding="utf-8"))
        cls.copies = copying.image_copies(cls.legacy)

    def test_every_old_image_link_is_planned_once_with_its_current_address(self):
        self.assertEqual(len(self.copies), 106)
        for old_key, current_key in self.copies.items():
            self.assertTrue(old_key.startswith("static/"), old_key)
            self.assertTrue(current_key.startswith("assets/"), current_key)

    def test_a_dry_run_writes_nothing(self):
        s3 = FakeS3({key: image() for key in self.copies.values()})
        out = io.StringIO()
        counts = copying.run(s3, "bucket", self.copies, apply=False, out=out)
        self.assertEqual(counts, {"copy": 106, "exists": 0, "missing": 0})
        self.assertEqual(s3.copied, [])
        self.assertIn("would copy", out.getvalue())

    def test_applying_copies_inside_s3_and_marks_each_copy_as_a_forwarding_object(self):
        s3 = FakeS3({key: image() for key in self.copies.values()})
        copying.run(s3, "bucket", self.copies, apply=True, out=io.StringIO())
        self.assertEqual(len(s3.copied), 106)
        for call in s3.copied:
            self.assertEqual(call["Metadata"], {"papyrus-inputs": "forwarding-page"})
            self.assertEqual(call["MetadataDirective"], "REPLACE")
            self.assertEqual(call["ContentType"], "image/png")
            self.assertEqual(call["CacheControl"], "public, max-age=31536000")
            self.assertEqual(call["CopySource"]["Bucket"], "bucket")

    def test_nothing_is_overwritten_and_a_missing_source_is_skipped(self):
        old_a, old_b, old_c = sorted(self.copies)[:3]
        s3 = FakeS3({self.copies[old_a]: image(), self.copies[old_b]: image(), old_b: image(), })
        counts = copying.run(s3, "bucket", {old_a: self.copies[old_a], old_b: self.copies[old_b], old_c: self.copies[old_c]}, apply=True, out=io.StringIO())
        self.assertEqual(counts, {"copy": 1, "exists": 1, "missing": 1})
        self.assertEqual([call["Key"] for call in s3.copied], [old_a])


if __name__ == "__main__":
    unittest.main()
