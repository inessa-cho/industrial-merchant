"""Standard (non-oracle) player/agent interface.

``PlayerInterface`` exposes only player-visible information and actions. It holds the game in a private
attribute and offers no snapshot/restore, no other-country markets and no future news. Give this object,
not the ``Game``, to standard agents (Agent Lab EXPERIMENT_SPEC §2).
"""


class PlayerInterface:
    __slots__ = ("__game",)

    def __init__(self, game):
        self.__game = game

    def observe(self, include_log=True, include_news_history=True):
        return self.__game.observe(include_log=include_log, include_news_history=include_news_history)

    def public_info(self):
        return self.__game.public_info()

    def valid_actions(self):
        return self.__game.valid_actions()

    def act(self, action):
        return self.__game.act(action)

    def end_day(self):
        return self.__game.end_day()

    def is_finished(self):
        return self.__game.is_finished()

    def final_report(self):
        return self.__game.final_report()

    def observation_log(self, commodity=None):
        return self.__game.observation_log(commodity)
