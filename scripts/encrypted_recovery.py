"""Disposable GnuPG exercise for synthetic local recovery. No production keys."""
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import os
import shutil
import subprocess
import tarfile
import tempfile


def binary():
    path = shutil.which(os.environ.get("GPG_BIN", "gpg"))
    if not path:
        raise RuntimeError("Install GnuPG or set GPG_BIN for the local encrypted recovery drill.")
    return Path(path).resolve()


@contextmanager
def test_keys(backup_env=None):
    """Use a fresh recovery identity and a different public-only backup home."""
    gpg = binary()
    conf = gpg.with_name("gpgconf" + gpg.suffix)
    if not conf.is_file():
        raise RuntimeError("The drill requires gpgconf alongside gpg.")
    with tempfile.TemporaryDirectory(prefix="sh-key-") as tmp:
        base = Path(tmp)
        for name in ("restore", "backup"):
            (base / name).mkdir(mode=0o700)

        def directory_name(name):
            path = base / name
            # Git for Windows provides MSYS GnuPG, which needs POSIX paths.
            convert = gpg.with_name("cygpath.exe")
            if os.name == "nt" and convert.is_file() and gpg.with_name("msys-2.0.dll").is_file():
                return subprocess.check_output([convert, "-u", path], text=True).strip()
            return str(path)

        def invoke(home, *arguments, data=b"", require_missing_key=False):
            directory = directory_name(home)
            result = subprocess.run(
                [gpg, "--no-options", "--homedir", directory, "--batch", "--no-tty",
                 "--no-auto-key-retrieve", "--disable-dirmngr", *arguments],
                cwd=base, input=data, capture_output=True, timeout=60)
            if require_missing_key:
                if not result.returncode or result.stdout or b"[GNUPG:] NO_SECKEY " not in result.stderr:
                    raise RuntimeError("Expected missing private key with no plaintext output")
            elif result.returncode:
                raise RuntimeError(f"Unexpected GnuPG exit status {result.returncode}")
            return result.stdout

        try:
            invoke("restore", "--pinentry-mode", "loopback", "--passphrase-fd", "0",
                   "--quick-generate-key", "Local recovery <test@example.invalid>", "rsa3072", "encr", "1d",
                   data=b"\n")
            public = invoke("restore", "--export")
            if not public:
                raise RuntimeError("No temporary public key")
            invoke("backup", "--no-autostart", "--import", data=public)
            fingerprint = next(line.split(b":")[9].decode("ascii") for line in
                               invoke("restore", "--with-colons", "--fingerprint").splitlines()
                               if line.startswith(b"fpr:"))
            if backup_env is not None:
                backup_env.update(BACKUP_RECIPIENT=fingerprint, BACKUP_GNUPGHOME=directory_name("backup"),
                                  GPG_BIN=str(gpg))
            yield invoke, fingerprint
        finally:
            subprocess.run([conf, "--homedir", directory_name("restore"), "--kill", "gpg-agent"],
                           cwd=base, capture_output=True, check=True, timeout=20)


MEMBERS = ("database.dump", "media.tar", "manifest.json", "contents", "migrations", "revision", "cutoff")


def unpack(data, destination, *, scheduled=False):
    """Only accept the fixed drill layout. Never use member paths to choose output paths."""
    members = tuple(name for name in MEMBERS if not scheduled or name != "manifest.json")
    with tarfile.open(fileobj=BytesIO(data), mode="r:") as archive:
        entries = archive.getmembers()
        if (len(entries) != len(members) or {item.name for item in entries} != set(members)
                or any(not item.isfile() or item.issparse() for item in entries)):
            raise ValueError("Unexpected recovery bundle layout")
        destination.mkdir(mode=0o700)
        for name in members:
            with archive.extractfile(name) as source, (destination / name).open("xb") as target:
                shutil.copyfileobj(source, target)


def seal(root, keys):
    invoke, fingerprint = keys
    data = BytesIO()
    with tarfile.open(fileobj=data, mode="w") as archive:
        for name in MEMBERS:
            archive.add(root / name, arcname=name, recursive=False)
    ciphertext = invoke("backup", "--no-autostart", "--trust-model", "always",
                        "--recipient", fingerprint, "--encrypt", data=data.getvalue())
    if not ciphertext or ciphertext == data.getvalue():
        raise RuntimeError("Missing encrypted bundle")
    path = root / "synthetic.tar.gpg"
    with path.open("xb") as stream:
        stream.write(ciphertext)
    return path, sha256(ciphertext).hexdigest()


def recover(keys, ciphertext, expected_digest, destination, *, scheduled=False):
    if sha256(ciphertext).hexdigest() != expected_digest:
        raise ValueError("Encrypted backup checksum mismatch")
    invoke, _ = keys
    unpack(invoke("restore", "--decrypt", data=ciphertext), destination, scheduled=scheduled)


def negative_checks(keys, path, expected_digest):
    ciphertext = path.read_bytes()
    invoke, _ = keys
    invoke("backup", "--no-autostart", "--status-fd", "2", "--decrypt",
           data=ciphertext, require_missing_key=True)
    target = path.parent / "rejected"
    try:
        recover(keys, ciphertext[:-1], expected_digest, target)
    except ValueError as exc:
        if "checksum" not in str(exc) or target.exists():
            raise
    else:
        raise RuntimeError("Incomplete copy accepted")
    print("PASS public-only backup identity cannot decrypt and incomplete backup rejected", flush=True)
