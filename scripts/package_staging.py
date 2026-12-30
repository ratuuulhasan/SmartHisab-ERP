"""Create an internal staging ZIP from a committed source tree. No runtime data."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("apps", "config", "templates", "static", "manage.py", "passenger_wsgi.py", "requirements.txt",
           "scripts/check_staging.py", "docs/THIRD_PARTY.md", "docs/licenses", ".env.example")


def main():
    git = ["git", "-c", "safe.directory=" + ROOT.as_posix()]
    commit = subprocess.check_output([*git, "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    subprocess.run([*git, "diff", "--quiet", commit, "--", *SOURCES], cwd=ROOT, check=True)
    source = subprocess.check_output(
        [*git, "-c", "core.autocrlf=false", "archive", "--format=zip", commit, "--", *SOURCES], cwd=ROOT
    )
    output = BytesIO()
    with ZipFile(BytesIO(source)) as archive, ZipFile(output, "w") as package:
        for info in sorted(archive.infolist(), key=lambda i: i.filename):
            if info.is_dir():
                continue
            path = Path(info.filename)
            if (path.is_absolute() or ".." in path.parts or (info.external_attr >> 16) & 0o170000 == 0o120000
                    or path.name.startswith(".env") and info.filename != ".env.example"
                    or path.suffix.lower() in {".sqlite3", ".log", ".pem", ".key", ".dump", ".pyc", ".zip"}):
                raise ValueError("Unexpected archive member")
            item = ZipInfo(info.filename)
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            package.writestr(item, archive.read(info), compress_type=ZIP_DEFLATED)
    payload = output.getvalue()
    with ZipFile(BytesIO(payload)) as check:
        if check.testzip() or not set(SOURCES[4:8]).issubset(check.namelist()):
            raise ValueError("Incomplete archive")
        print(len(check.namelist()), "verified members")
    digest = sha256(payload).hexdigest()
    name = f"SmartHisab-ERP-staging-{digest[:12]}.zip"
    for filename, content in ((name, payload), (name + ".sha256", f"{digest}  {name}\n".encode("ascii"))):
        path = ROOT / filename
        if path.exists() and path.read_bytes() == content:
            continue
        with path.open("xb") as stream:
            stream.write(content)
    print("Source", commit)
    print(digest, name)


if __name__ == "__main__":
    main()
