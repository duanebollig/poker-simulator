import pytest
from engine.game import Player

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