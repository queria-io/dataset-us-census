"""Stage only the approved Census road release from a single tar stream."""

import hashlib
import json
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

from validate_inputs import validate


def stage(stream):
    target = Path("data/tiger")
    manifest = Path("release.json")
    if target.exists() or manifest.exists():
        raise ValueError("Use an empty staging directory")
    target.parent.mkdir(exist_ok=True)
    with (
        tempfile.TemporaryDirectory(dir=target.parent) as tmp,
        tarfile.open(fileobj=stream, mode="r|") as archive,
    ):
        record = archive.next()
        if (
            not record
            or not record.isreg()
            or record.name != manifest.name
            or record.size > 2**20
        ):
            raise ValueError("Expected the road manifest first")
        release = json.load(archive.extractfile(record))
        data = json.dumps(release, sort_keys=True, separators=(",", ":")).encode()
        if (
            hashlib.sha256(data).hexdigest()
            != Path("release.sha256").read_text().strip()
        ):
            raise ValueError("Unreviewed road release")
        parts = release["parts"]
        pending = {f"data/tiger/{code}.parquet": info for code, info in parts.items()}
        if set(parts) != set(json.loads(Path("regions.json").read_text())):
            raise ValueError("Unexpected county set")
        folder = Path(tmp) / "tiger"
        folder.mkdir()
        while (entry := archive.next()) is not None:
            spec = pending.pop(entry.name, None)
            if not spec or not entry.isreg() or entry.size != spec["bytes"]:
                raise ValueError("Unexpected road member")
            dest = folder / Path(entry.name).name
            with dest.open("xb") as out:
                shutil.copyfileobj(archive.extractfile(entry), out)
            with dest.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != spec["sha256"]:
                    raise ValueError("Road checksum mismatch")
        if pending:
            raise ValueError("Incomplete road delivery")
        staged = Path(tmp) / manifest.name
        staged.write_bytes(data)
        folder.rename(target)
        staged.rename(manifest)
    validate()


if __name__ == "__main__":
    if sys.argv[1:] == ["--stdin"]:
        stage(sys.stdin.buffer)
    else:
        # The reviewed location is part of the release, never a credential.
        url = Path("road-source.txt").read_text().strip()
        parsed = urlsplit(url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username
            or parsed.query
        ):
            raise ValueError("Expected a public HTTPS release URL")
        with urlopen(url, timeout=120) as stream:
            if urlsplit(stream.url).scheme != "https":
                raise ValueError("Insecure release URL")
            stage(stream)
