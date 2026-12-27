#!/usr/bin/env python3
"""Downloads the files of sets/*.json to files/<set>/ and checks each SHA-256.

    python3 fetch.py [SET...]

Python standard library only. No file is part of this repository.
"""
import hashlib
import io
import json
import pathlib
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent


class Remote(io.RawIOBase):
    """A remote file that is read in parts, so that one document does not cost a download of 2 GB."""

    def __init__(self, url):
        self.url, self.at = url, 0
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as reply:
            self.size = int(reply.headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, offset, whence=0):
        self.at = (0, self.at, self.size)[whence] + offset
        return self.at

    def readinto(self, buffer):
        end = min(self.size, self.at + len(buffer))
        if end <= self.at:
            return 0
        part = urllib.request.Request(self.url, headers={"Range": f"bytes={self.at}-{end - 1}"})
        with urllib.request.urlopen(part, timeout=60) as reply:
            if reply.status != 206:
                raise OSError("the server does not send parts of the file")
            data = reply.read()
        buffer[:len(data)] = data
        self.at += len(data)
        return len(data)


def get(url):
    with urllib.request.urlopen(url, timeout=120) as reply:
        return reply.read()


def contents(spec, wanted):
    """Yields each wanted entry with its bytes."""
    if "generator_url" in spec:
        with tempfile.TemporaryDirectory() as temp:
            with tarfile.open(fileobj=io.BytesIO(get(spec["generator_url"]))) as archive:
                archive.extractall(temp, filter="data")
            script = next(pathlib.Path(temp).glob("*/scripts/conformance/defectset/generate.py"))
            subprocess.run([sys.executable, "-B", str(script), f"{temp}/out"], check=True, stdout=subprocess.DEVNULL)
            for entry in wanted:
                yield entry, pathlib.Path(temp, "out", "plain", entry["file"]).read_bytes()
    elif "archive_sha256" in spec:
        data = get(spec["archive_url"])
        check("archive", data, spec["archive_sha256"])
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for entry in wanted:
                yield entry, archive.read(entry["member"])
    elif "archive_url" in spec:
        with zipfile.ZipFile(io.BufferedReader(Remote(spec["archive_url"]), 1 << 20)) as archive:
            for entry in wanted:
                yield entry, archive.read(entry["member"])
    else:
        with ThreadPoolExecutor(8) as pool:
            urls = [spec["base_url"] + urllib.parse.quote(entry["path"]) for entry in wanted]
            yield from zip(wanted, pool.map(get, urls))


def check(name, data, expected):
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise SystemExit(f"{name}: SHA-256 is {actual}, expected {expected}. The source has changed.")


def main(names):
    for name in names or sorted(path.stem for path in (ROOT / "sets").glob("*.json")):
        spec = json.loads((ROOT / "sets" / f"{name}.json").read_text())
        folder = ROOT / "files" / name
        folder.mkdir(parents=True, exist_ok=True)
        wanted = []
        for entry in spec["files"]:
            path = folder / entry["file"]
            if path.exists():
                check(path, path.read_bytes(), entry["sha256"])
            else:
                wanted.append(entry)
        if wanted:
            for entry, data in contents(spec, wanted):
                check(f"{name}/{entry['file']}", data, entry["sha256"])
                (folder / entry["file"]).write_bytes(data)
        extra = {path.name for path in folder.iterdir()} - {entry["file"] for entry in spec["files"]}
        if extra:
            raise SystemExit(f"{folder} has files that are not in the set: {sorted(extra)[:5]}")
        print(f"{name}: {len(spec['files'])} files")


if __name__ == "__main__":
    main(sys.argv[1:])
