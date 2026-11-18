"""Industrial Merchant headless game engine.

    from industrial_merchant import Game, PlayerInterface
    game = Game.new(master_seed=42)                 # approved dataset + default configuration
    player = PlayerInterface(game)                  # standard-agent view
    obs = player.observe(); player.act({"type": "buy", "commodity": "steel", "quantity": 5})

See docs/ENGINE_API.md.
"""
from .engine import Game, ActionResult, EngineError, SaveError, ENGINE_VERSION, SAVE_FORMAT_VERSION, ACTION_TYPES
from .config import Config, ConfigError
from .content import Content, ContentError
from .interface import PlayerInterface
from .privileged import DiagnosticAccess
from .rng import rng_record, RNG_VERSION
from .saves import RunSave
from .presentation import NewsPresentation

__version__ = ENGINE_VERSION
__all__ = ["Game", "ActionResult", "EngineError", "SaveError", "ENGINE_VERSION", "SAVE_FORMAT_VERSION", "ACTION_TYPES",
           "Config", "ConfigError", "Content", "ContentError", "PlayerInterface", "DiagnosticAccess", "rng_record",
           "RNG_VERSION", "RunSave", "NewsPresentation"]
