import pytest
from engine.card import Card, Deck


def test_invalid_rank():
    with pytest.raises(ValueError):
        Card(99, "s")

def test_invalid_suite():
    with pytest.raises(ValueError):
        Card(5, "x")

def test_all_unique_cards():
    deck = Deck()
    assert(len(set(deck.cards))) == 52

def test_bad_draw():
    deck = Deck()
    with pytest.raises(ValueError):
        deck.draw(0)
    with pytest.raises(ValueError):
        deck.draw(53)

def test_draw_removes_cards():
    deck = Deck()
    drawn = deck.draw(5)
    assert len(drawn) == 5
    assert len(deck.cards) == 47

def test_draw_too_large():
    deck = Deck()
    deck.draw(52)
    with pytest.raises(ValueError):
        deck.draw(10)

def test_drawn_and_deck_still_unique():
    deck = Deck()
    drawn = deck.draw(5)
    assert(len(set(deck.cards + drawn))) == 52

def test_same_seed_same_order():
    assert Deck(seed=1).cards == Deck(seed=1).cards

def test_different_seed_different_order():
    assert Deck(seed=1).cards != Deck(seed=2).cards