"""Shared test helpers. Tests use only the standard library (unittest)."""
import json, shutil, sys, tempfile
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "examples"))

from industrial_merchant import Config, Content, Game, PlayerInterface, DiagnosticAccess  # noqa: E402
from industrial_merchant.rng import PCG64  # noqa: E402


@lru_cache(maxsize=None)
def default_cfg_content():
    cfg = Config.load()
    return cfg, Content.load(cfg)


def new_game(seed=1, overrides=None):
    if overrides is None:
        cfg, content = default_cfg_content()
        return Game(seed, cfg, content)
    cfg = Config.load(overrides=overrides)
    return Game(seed, cfg, Content.load(cfg))


class TempData:
    """Copy of data/ (without the corpus) that a test can edit; removed on exit."""

    def __enter__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="im-test-"))
        self.dir = self.tmp / "data"
        for sub in ("economy", "news", "schemas", "manifests"):
            shutil.copytree(ROOT / "data" / sub, self.dir / sub)
        return self

    def __exit__(self, *exc):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def edit_json(self, rel, fn):
        p = self.dir / rel
        d = json.loads(p.read_text())
        fn(d)
        p.write_text(json.dumps(d))

    def edit_episodes(self, fn):
        p = self.dir / "news/episodes.jsonl"
        eps = [json.loads(l) for l in p.read_text().splitlines()]
        fn(eps)
        p.write_text("".join(json.dumps(e) + "\n" for e in eps))

    def load(self, verify_manifest=False, overrides=None):
        cfg = Config.load(overrides=overrides, content_dir=self.dir)
        return Content.load(cfg, content_dir=self.dir, verify_manifest=verify_manifest)


def market_of(game, country, commodity):
    return game.s["markets"].get(f"{country}/{commodity}")


def go_to_day(game, day):
    while game.day < day:
        assert game.end_day().ok
    return game


def full_state(game):
    """Everything that defines the game: state + RNG states (for atomicity and equivalence checks)."""
    return json.dumps({"s": game.s, "rng": game.rng.get_state()}, sort_keys=True)


def zero_noise():
    """Overrides that remove all randomness from prices and inventory (for exact formula checks)."""
    return {"economy": {"random_drift": {"sd": 0.0, "bounds": [0.0, 0.0]},
                        "k_variation": {"step_sd": 0.0}, "inventory_u": {"bounds": [0.0, 0.0]}}}
