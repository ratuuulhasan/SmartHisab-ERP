"""Offline comparison of a trusted staging ZIP with the reviewed checkout. Run in the QA venv."""
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
ASSETS = (
    "static/vendor/bootstrap/bootstrap-grid.min.css",
    "static/vendor/chartjs/chart.umd.min.js",
    "static/vendor/htmx.org/htmx.min.js",
    "apps/accounting/fonts/NotoSansBengali-Regular.ttf",
)
NOTICES = (
    "static/vendor/bootstrap/LICENSE",
    "static/vendor/chartjs/LICENSE.md",
    "static/vendor/chartjs/color-LICENSE.md",
    "static/vendor/htmx.org/LICENSE",
    "apps/accounting/fonts/OFL.txt",
    "docs/licenses/PyOTP-2.12.5.txt",
)


def verify(archive):
    inventory = (ROOT / "docs/THIRD_PARTY.md").read_text(encoding="utf8").lower()
    pins = installed = 0
    for name in (*ASSETS, *NOTICES, "requirements.txt", "docs/THIRD_PARTY.md"):
        data = archive.read(name)
        expected = (ROOT / name).read_bytes()
        if not name.endswith(".ttf"):
            data = data.replace(b"\r\n", b"\n")
            expected = expected.replace(b"\r\n", b"\n")
        if not data.strip() or data != expected:
            raise ValueError(f"Missing or changed file {name}")
        if name in ASSETS and sha256(archive.read(name)).hexdigest() not in inventory:
            raise ValueError(f"Unrecorded digest for {name}")
    for line in archive.read("requirements.txt").decode().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        req = Requirement(line)
        pin = str(req.specifier)
        if not re.fullmatch(r"==[\w.+-]+", pin) or f"|[{req.name} {pin[2:]}]".lower() not in inventory:
            raise ValueError(f"Missing exact inventory entry for {req.name}")
        pins += 1
        if req.marker is None or req.marker.evaluate():
            if version(req.name) != pin[2:]:
                raise ValueError(f"Installed version differs for {req.name}")
            installed += 1
    return pins, installed


def main(path):
    digest = sha256(path.read_bytes()).hexdigest()
    if Path(str(path) + ".sha256").read_text().split() != [digest, path.name]:
        raise ValueError("Archive checksum mismatch")
    with ZipFile(path) as archive:
        if archive.testzip() or len(set(archive.namelist())) != len(archive.namelist()):
            raise ValueError("Corrupt or duplicate archive entries")
        pins, installed = verify(archive)
    print(f"Matched {pins} runtime pins, {installed} applicable installs, "
          f"{len(ASSETS)} asset digests and {len(NOTICES)} notices")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
