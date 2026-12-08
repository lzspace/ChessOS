#!/usr/bin/env python3
"""Build the reviewed Stockfish commit and record all binary/network hashes."""
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
from pathlib import Path

COMMIT = "03e27488f3d21d8ff4dbf3065603afa21dbd0ef3"
NETWORKS = ("nn-1c0000000000.nnue", "nn-37f18f62d772.nnue")


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def download(url, target):
    request = urllib.request.Request(url, headers={"User-Agent": "PersonalChessTrainer/0.3"})
    with urllib.request.urlopen(request, timeout=60) as response, target.open("wb") as file:
        shutil.copyfileobj(response, file)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=Path(__file__).resolve().parents[1] / ".engine/stockfish-17.1")
    args = parser.parse_args()
    target = args.destination.resolve()
    if target.exists():
        raise SystemExit("Ziel existiert bereits. Für einen neuen Build ein neues Zielverzeichnis angeben.")
    with tempfile.TemporaryDirectory(prefix="chess-stockfish-") as temporary:
        temp = Path(temporary)
        archive = temp / "source.tar.gz"
        download(f"https://github.com/official-stockfish/Stockfish/archive/{COMMIT}.tar.gz", archive)
        with tarfile.open(archive) as source:
            source.extractall(temp, filter="data")
        source = temp / ("Stockfish-" + COMMIT)
        nets = {}
        for name in NETWORKS:
            path = source / "src" / name
            download("https://tests.stockfishchess.org/api/nn/" + name, path)
            nets[name] = sha(path)
            if not nets[name].startswith(name[3:15]):
                raise SystemExit("NNUE-Prüfsumme stimmt nicht mit dem gepinnten Dateinamen überein.")
        machine = platform.machine().lower()
        # Stockfish's Darwin Makefile maps apple-silicon to clang's arm64.
        # Generic armv8 would instead be forwarded as invalid '-arch armv8'.
        architecture = ("apple-silicon" if platform.system() == "Darwin" else "armv8") if machine in ("arm64", "aarch64") else "x86-64" if machine in ("x86_64", "amd64") else None
        if architecture is None:
            raise SystemExit("Nicht unterstützte Zielarchitektur.")
        compiler = "clang" if platform.system() == "Darwin" else "gcc"
        command = ["make", "-j2", "build", "ARCH=" + architecture, "COMP=" + compiler]
        subprocess.run(command, cwd=source / "src", check=True)
        # Publish only a complete installation. Retain the exact source for GPL delivery.
        bundle = temp / "bundle"
        bundle.mkdir()
        shutil.copy2(source / "src/stockfish", bundle / "stockfish")
        shutil.copy2(archive, bundle / "source.tar.gz")
        for name in ("Copying.txt", "AUTHORS"):
            shutil.copy2(source / name, bundle / name)
        for name in NETWORKS:
            shutil.copy2(source / "src" / name, bundle / name)
        manifest = dict(version="Stockfish 17.1", source_commit=COMMIT, source_url=f"https://github.com/official-stockfish/Stockfish/tree/{COMMIT}",
                        source_archive_sha256=sha(archive), binary_sha256=sha(bundle / "stockfish"), networks=nets,
                        build_command=command, machine=machine, compiler=compiler, license="GPL-3.0-or-later")
        (bundle / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(bundle, target)
        os.chmod(target / "stockfish", 0o755)
    print(f"Stockfish 17.1 installiert: {target}")


if __name__ == "__main__":
    main()
