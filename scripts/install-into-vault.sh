#!/usr/bin/env bash
# Install skills without replacing unrelated or locally changed copies.
# Usage: bash scripts/install-into-vault.sh /path/to/vault
set -euo pipefail
[ "$#" -eq 1 ] || { echo "Usage: bash scripts/install-into-vault.sh /path/to/vault" >&2; exit 1; }
command -v python3 >/dev/null || {
  echo "Vault copy needs python3 (3.8+). Use the native plugin route instead; nothing was installed." >&2
  exit 1
}
SRC="$(cd "$(dirname "$0")/.." && pwd)/skills"
python3 - "$SRC" "$1" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

if sys.version_info < (3, 8):
    sys.exit("Vault copy needs Python 3.8+. Use the native plugin route instead; nothing was installed.")

source, vault = map(Path, sys.argv[1:])
state = vault / ".unkillable-skills-install"
manifest = state / "baselines.json"


def fail(message):
    raise RuntimeError(message)


def exists(path):
    return path.exists() or path.is_symlink()


def directory(path):
    if path.is_symlink() or not path.is_dir():
        fail(f"Not a real directory: {path}")


def digest(root):
    directory(root)
    result = hashlib.sha256()

    def record(data):
        result.update(len(data).to_bytes(8, "big"))
        result.update(data)

    def visit(path, relative):
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode):
            fail(f"Symlink is not supported: {path}")
        # The staged tree replaces both files and directories, including their modes.
        record(stat.S_IMODE(info.st_mode).to_bytes(2, "big"))
        if stat.S_ISDIR(info.st_mode):
            record(b"directory")
            record(os.fsencode(relative))
            for child in sorted(path.iterdir(), key=lambda p: os.fsencode(p.name)):
                visit(child, relative / child.name)
        elif stat.S_ISREG(info.st_mode):
            record(b"file")
            record(os.fsencode(relative))
            result.update(info.st_size.to_bytes(8, "big"))
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    result.update(chunk)
        else:
            fail(f"Special file is not supported: {path}")

    visit(root, Path("."))
    return result.hexdigest()


try:
    directory(vault)
    directory(source)
    skills = sorted(p for p in source.iterdir() if p.is_dir() or p.is_symlink())
    if not skills:
        fail(f"No skills found in {source}")
    source_hashes = {}
    for skill in skills:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill.name):
            fail(f"Invalid skill name: {skill.name}")
        source_hashes[skill.name] = digest(skill)
        if not (skill / "SKILL.md").is_file():
            fail(f"Missing SKILL.md: {skill}")

    targets = [vault / ".agents" / "skills", vault / ".claude" / "skills"]
    for target in targets:
        for parent in (target.parent, target):
            if exists(parent):
                directory(parent)

    baselines = {}
    if exists(state):
        directory(state)
        if manifest.is_symlink() or not manifest.is_file():
            fail(f"Unrecognized installer state: {state}")
        baselines = json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(baselines, dict) or any(
            not isinstance(k, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", k)
            or not isinstance(v, str) or not re.fullmatch(r"[0-9a-f]{64}", v)
            for k, v in baselines.items()
        ):
            fail(f"Invalid installer state: {manifest}")

    # Preflight both targets before creating directories or changing files.
    updates = []
    for target in targets:
        for skill in skills:
            dest = target / skill.name
            expected = baselines.get(skill.name)
            if exists(dest):
                current = digest(dest)
                if current != source_hashes[skill.name] and current != expected:
                    fail(f"Unmanaged or locally changed skill, not overwriting: {dest}. Move it aside or reconcile it manually.")
                if current != source_hashes[skill.name]:
                    updates.append((skill, dest, current))
            else:
                updates.append((skill, dest, None))

    new_baselines = {**baselines, **source_hashes}
    if not updates and new_baselines == baselines and exists(manifest):
        print("Skills already up to date; no changes made.")
    else:
        # Stage all copies first; keep old trees until every update and the manifest succeed.
        staged = []
        applied = []
        metadata_temp = None
        created_state = not exists(state)
        try:
            for skill, dest, expected in updates:
                dest.parent.mkdir(parents=True, exist_ok=True)
                staging = Path(tempfile.mkdtemp(prefix=".unkillable-stage-", dir=dest.parent))
                staged.append(staging)
                shutil.copytree(skill, staging / "new")
                if digest(staging / "new") != source_hashes[skill.name]:
                    fail(f"Source changed during installation: {skill}")
            state.mkdir(exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=state, prefix=".baselines-", delete=False) as out:
                metadata_temp = Path(out.name)
                json.dump(new_baselines, out, sort_keys=True, indent=2)
                out.write("\n")
            for (skill, dest, expected), staging in zip(updates, staged):
                current = digest(dest) if exists(dest) else None
                if current != expected:
                    fail(f"Skill changed during installation, not overwriting: {dest}")
                item = [dest, staging / "previous", False, False]
                applied.append(item)
                if expected is not None:
                    os.rename(dest, item[1])
                    item[2] = True
                os.rename(staging / "new", dest)
                item[3] = True
            os.replace(metadata_temp, manifest)
            metadata_temp = None
        except (OSError, RuntimeError):
            failures = []
            for dest, backup, moved, installed in reversed(applied):
                try:
                    if installed:
                        shutil.rmtree(dest)
                    if moved:
                        os.rename(backup, dest)
                except OSError as exc:
                    failures.append(f"{dest}: {exc}; backup: {backup}")
            if failures:
                fail("Rollback incomplete: " + "; ".join(failures))
            raise
        finally:
            if metadata_temp is not None:
                metadata_temp.unlink(missing_ok=True)
            for staging in staged:
                if not exists(staging / "previous"):
                    shutil.rmtree(staging)
            if created_state and exists(state) and not exists(manifest):
                state.rmdir()
        # Successful upgrades no longer need the backups.
        for staging in staged:
            shutil.rmtree(staging, ignore_errors=True)
        print(f"Installed {len(skills)} skills into both targets.")
except (OSError, RuntimeError, ValueError) as exc:
    print(f"Install stopped: {exc}", file=sys.stderr)
    sys.exit(1)
PY
