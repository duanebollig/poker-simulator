from engine.card import Card
from engine.evaluator import score_five, straight_high, HandType


def hand(ranks: list[int], suits="cdshc") -> list[Card]:
    assert len(ranks) == 5
    return [Card(r, s) for r, s in zip(ranks, suits)]

def test_high_card():
    assert score_five(hand([13, 5, 7, 8, 4])) == (0, 13, 8, 7, 5, 4)

def test_pair():
    assert score_five(hand([2, 13, 13, 4, 6])) == (1, 13, 6, 4, 2)

def test_two_pair():
    assert score_five(hand([12, 13, 12, 13, 2])) == (2, 13, 12, 2)

def test_three():
    assert score_five(hand([8, 8, 8, 3, 5])) == (3, 8, 5, 3)

def test_full_house():
    assert score_five(hand([2, 2, 13, 13, 13])) == (6, 13, 2)

def test_four():
    assert score_five(hand([2, 5, 5, 5, 5])) == (7, 5, 2)

def test_low_pair_beats_ace_high():
    assert score_five(hand([2, 2, 13, 12, 11])) > score_five(hand([14, 13, 9, 5, 2]))

def test_nine_high():
    assert straight_high([9, 8, 7, 6, 5]) == 9

def test_wheel():
    assert straight_high([14, 5, 4, 3, 2]) == 5

def test_not_straight():
    assert straight_high([9, 8, 7, 6, 4]) == 0

def test_straight_flush():
    assert score_five(hand([9, 8, 7, 6, 5], "sssss")) == (HandType.STRAIGHT_FLUSH, 9)

def test_flush():
    assert score_five(hand([3, 8, 4, 2, 13], "sssss")) == (HandType.FLUSH, 13, 8, 4, 3, 2)

def test_straight():
    assert score_five(hand([4, 2, 3, 5, 6])) == (HandType.STRAIGHT, 6)

def test_six_straight_beats_wheel():
    assert score_five(hand([6, 5, 4, 3, 2])) > score_five(hand([14, 5, 4, 3, 2]))
