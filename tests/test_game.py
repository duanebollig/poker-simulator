import pytest
from engine.game import Player, Game

def test_place_bet_moves_chips():
    p = Player("me", 100)
    p.place_bet(10)
    p.place_bet(20)
    assert p.stack == 70
    assert p.bet == 30

def test_bad_bet():
    p = Player("me", 100)
    with pytest.raises(ValueError):
        p.place_bet(0)
    with pytest.raises(ValueError):
        p.place_bet(110)

def test_start_hand():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    assert (me.stack, me.bet) == (99, 1)
    assert (bot.stack, bot.bet) == (98, 2)
    assert len(me.hole) == len(bot.hole) == 2
    assert len(game.deck.cards) == 48
