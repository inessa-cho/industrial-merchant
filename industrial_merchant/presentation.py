"""UI presentation adapter (OP-GAME-13, resolved 2026-11-18).

Normal player/agent observations carry news text only, never episode ids or image metadata. The future
graphical UI still has to show each day's illustration, so it gets this narrowly scoped adapter instead:

    ui = NewsPresentation(game)
    ui.current_image()        -> {"day": 12, "image_path": "assets/news/news-024.png"}
    ui.image_for_day(5)       -> the illustration of an already revealed day

It returns only the asset path of a news item that has already been revealed. It never returns effects,
affected commodities, rates, future days or any other economic data. It is for UI code, not for agents:
the file name identifies the episode, so giving this object to an agent would reopen the OP-GAME-13 leak.
"""
from pathlib import PurePosixPath

ASSET_DIR = PurePosixPath("assets/news")    # ASSET_SPEC §2: assets/news/<episode_id>.png


class NewsPresentation:
    __slots__ = ("__game",)

    def __init__(self, game):
        self.__game = game

    def image_for_day(self, day):
        g = self.__game
        if not isinstance(day, int) or isinstance(day, bool) or not 1 <= day <= g.day:
            raise ValueError(f"only revealed days 1..{g.day} have a presentable image")
        ep = g.content.episodes[g.s["news_schedule"][day - 1]]
        return {"day": day, "image_path": str(ASSET_DIR / ep["image"])}

    def current_image(self):
        return self.image_for_day(self.__game.day)
