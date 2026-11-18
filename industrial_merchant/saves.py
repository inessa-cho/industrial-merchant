"""Save files: atomic, versioned JSON (docs/SAVE_FORMAT.md).

Slots follow config ``save`` (OP-GAME-11 open; provisional default: 3 manual slots plus one autosave slot
written after each day start). Saving is allowed only between actions; the engine refuses to serialize while
an action is executing, and autosave runs from a post-action hook, after the state is consistent.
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


class SaveManager:
    def __init__(self, directory, game_config):
        self.dir = Path(directory)
        self.slots = game_config["save"]["manual_slots"]
        self.autosave_mode = game_config["save"]["autosave"]

    def slot_path(self, slot):
        if slot == "autosave":
            return self.dir / "autosave.json"
        if not isinstance(slot, int) or not 1 <= slot <= self.slots:
            raise SaveError(f"slot must be 1..{self.slots} or 'autosave'")
        return self.dir / f"slot{slot}.json"

    def save(self, game, slot):
        return write_atomic(self.slot_path(slot), game)

    def load(self, slot, content_dir=None):
        return read(self.slot_path(slot), content_dir=content_dir)

    def list(self):
        out = {}
        for slot in list(range(1, self.slots + 1)) + ["autosave"]:
            p = self.slot_path(slot)
            if p.exists():
                try:
                    d = json.loads(p.read_text())
                    out[slot] = {"day": d["state"]["day"], "phase": d["state"]["phase"], "master_seed": d["master_seed"]}
                except (OSError, ValueError, KeyError):
                    out[slot] = {"error": "unreadable"}
        return out

    def enable_autosave(self, game):
        if self.autosave_mode == "off":
            return
        self.save(game, "autosave")
        def hook(g, res):
            if res.action.get("type") == "end_day":
                self.save(g, "autosave")
        game.add_post_action_hook(hook)
