"""Run from the project root with python -m unittest ci.test_prepare_roads."""

import hashlib
import io
import json
import tarfile
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path

from prepare_roads import stage


def sample(*members):
    body = io.BytesIO()
    with tarfile.open(mode="w", fileobj=body) as out:
        for name, value in members:
            entry = tarfile.TarInfo(name)
            entry.size = len(value)
            out.addfile(entry, io.BytesIO(value))
    body.seek(0)
    return body


class Delivery(unittest.TestCase):
    def test_gate(self):
        part = "data/tiger/11001.parquet"
        info = {"sha256": hashlib.sha256(b"abc").hexdigest(), "bytes": 3, "rows": 1}
        raw = json.dumps(
            {"kind": "tiger", "parts": {"11001": info}},
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
        header = ("release.json", raw)
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            Path("regions.json").write_text('["11001"]')
            Path("input-kind").write_text("tiger")
            Path("release.sha256").write_text(hashlib.sha256(raw).hexdigest())
            for invalid in [
                [("release.json", b"{}")],
                [header],
                [header, ("../escape", b"abc")],
                [header, (part, b"abc"), (part, b"abc")],
                [header, (part, b"def")],
            ]:
                with self.assertRaises(ValueError):
                    stage(sample(*invalid))
                self.assertFalse(Path("release.json").exists())
                self.assertFalse(Path("data/tiger").exists())
            stage(sample(header, (part, b"abc")))
            self.assertEqual(Path(part).read_bytes(), b"abc")
