import hashlib
import os
import sqlite3
import subprocess
import tarfile
import tempfile
from pathlib import Path
from time import sleep
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone


def digest(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def dump(target):
    db = settings.DATABASES["default"]
    if db["ENGINE"].endswith("sqlite3"):
        path = target / "database.sqlite3"
        source = sqlite3.connect(
            Path(db["NAME"]).resolve().as_uri() + "?mode=ro", uri=True
        )
        copy = sqlite3.connect(path)
        try:
            source.backup(copy)
            if copy.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise CommandError("SQLite backup failed validation")
        finally:
            copy.close()
            source.close()
    else:
        path = target / "database.dump"
        subprocess.run(
            [
                "pg_dump",
                "-Fc",
                "-h",
                db["HOST"],
                "-p",
                str(db["PORT"]),
                "-U",
                db["USER"],
                "-f",
                str(path),
                db["NAME"],
            ],
            check=True,
            env={**os.environ, "PGPASSWORD": db["PASSWORD"]},
        )
        subprocess.run(
            ["pg_restore", "--list", str(path)], check=True, stdout=subprocess.DEVNULL
        )
    return path


def snapshot(folder, keep):
    folder = folder.resolve()
    media = Path(settings.MEDIA_ROOT).resolve()
    if folder.is_relative_to(media) or folder.is_relative_to(
        Path(settings.STATIC_ROOT).resolve()
    ):
        raise CommandError("Keep backups outside public folders")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    name = timezone.now().strftime("rasta-%Y%m%dT%H%M%S%fZ.tar.gz")
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        target = Path(temp)
        db = dump(target)
        file = target / name
        with tarfile.open(file, "w:gz", compresslevel=4) as archive:
            archive.add(db, arcname=db.name)
            if media.exists():
                archive.add(
                    media,
                    arcname="media",
                    filter=lambda entry: (
                        entry if entry.isfile() or entry.isdir() else None
                    ),
                )
        with tarfile.open(file) as archive:
            with archive.extractfile(db.name) as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest(db):
                    raise CommandError("Database checksum mismatch")
        checksum = target / (name + ".sha256")
        checksum.write_text(f"{digest(file)}  {name}\n", encoding="ascii")
        for item in (file, checksum):
            item.chmod(0o600)
            item.replace(folder / item.name)
    files = sorted(folder.glob("rasta-????????T????????????Z.tar.gz"), reverse=True)
    for old in files[keep:]:
        marker = old.with_name(old.name + ".sha256")
        if (
            marker.is_file()
            and not marker.is_symlink()
            and not old.is_symlink()
            and marker.read_text().strip().endswith("  " + old.name)
        ):
            old.unlink()
            marker.unlink()
    return folder / name


class Command(BaseCommand):
    help = "Create a verified snapshot of the database and uploaded files"

    def add_arguments(self, parser):
        parser.add_argument(
            "--folder", type=Path, default=settings.BASE_DIR / "backups"
        )
        parser.add_argument("--keep", type=int, default=14)
        parser.add_argument("--daily", action="store_true")

    def handle(self, *args, **opts):
        if opts["keep"] < 1:
            raise CommandError("Retain at least one backup")
        while True:
            self.stdout.write(str(snapshot(opts["folder"], opts["keep"])))
            if not opts["daily"]:
                return
            sleep(86400)
