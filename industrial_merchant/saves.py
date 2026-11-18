"""Save files: atomic, versioned JSON (docs/SAVE_FORMAT.md).

Save policy (OP-GAME-11, resolved 2026-11-18):
  - one persistent save slot (one file) per game run; a manual save overwrites that same slot;
  - automatic save after every successfully completed action, including the day transition (end_day);
  - rejected actions are never saved (they change nothing), and nothing is saved during an action;
  - no historical restore points within a run;
  - persistence is optional: a Game has no file I/O unless a RunSave is attached (headless batches attach none).
"""
import json, os, tempfile
from pathlib import Path

from .engine import Game, SaveError


def write_atomic(path, game):
    """Serialize ``game`` and replace ``path`` atomically (temp file in the same directory, fsync, os.replace)."""
    path = Path(path)
    data = json.dumps(game.to_dict(), separators=(",", ":"), ensure_ascii=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return path


def read(path, content_dir=None, verify_manifest=True):
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise SaveError(f"cannot read save {path}: {e}") from e
    return Game.from_dict(d, content_dir=content_dir, verify_manifest=verify_manifest)


class RunSave:
    """The single save slot of one game run."""

    def __init__(self, path):
        self.path = Path(path)
        self.writes = 0

    def save(self, game):
        """Manual save: overwrite this run's slot with the current state (allowed only between actions)."""
        write_atomic(self.path, game)
        self.writes += 1
        return self.path

    def exists(self):
        return self.path.exists()

    def load(self, content_dir=None, verify_manifest=True):
        return read(self.path, content_dir=content_dir, verify_manifest=verify_manifest)

    def attach(self, game):
        """Enable autosave for ``game``: write the slot now and after every successful action. Returns ``game``."""
        self.save(game)

        def hook(g, res):
            if res.ok:
                self.save(g)
        game.add_post_action_hook(hook)
        return game
