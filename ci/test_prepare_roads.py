"""Check the release gate on a small real sample in an isolated directory."""

import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import duckdb

import prepare_roads as roads


class Delivery(unittest.TestCase):
    def test_sample(self):
        counties = roads.inventory()
        sample = {code: counties[code] for code in ("11001", "15005", "48301")}
        with (
            tempfile.TemporaryDirectory() as tmp,
            chdir(tmp),
            patch.object(roads, "inventory", return_value=sample),
        ):
            roads.prepare()
            roads.validate()
            with duckdb.connect() as db:
                counts = db.execute("""
                    select county_code, count(*), count(distinct source_record), count(geometry)
                    from 'data/tiger/*.parquet' group by 1 order by 1
                """).fetchall()
                self.assertEqual(
                    counts,
                    [
                        (c, n, n, n)
                        for c, n in [("11001", 13154), ("15005", 73), ("48301", 19)]
                    ],
                )
            with self.assertRaises(ValueError):
                roads.prepare()
            path = Path("data/tiger/15005.parquet")
            path.write_bytes(b"invalid")
            with self.assertRaises(ValueError):
                roads.validate()
            path.unlink()
            with self.assertRaises(ValueError):
                roads.validate()

    def test_invalid_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "11001.zip"
            source.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "changed Census ZIP"):
                roads.project(None, source, None, roads.inventory()["11001"])

    @patch("prepare_roads.time.sleep")
    @patch("shared.fetch.download")
    def test_stop_on_denial(self, download, sleep):
        for status in [403, 429]:
            download.reset_mock()
            download.side_effect = HTTPError(roads.BASE, status, "", {}, None)
            with self.assertRaises(HTTPError):
                roads.fetch_zip("11001", Path("11001.zip"))
            download.assert_called_once()
