from collections import Counter
from enum import IntEnum
from itertools import combinations

from engine.card import Card


WHEEL = [14, 5, 4, 3, 2]
HAND_SIZE = 5

class HandType(IntEnum):
    HIGH_CARD = 0
    PAIR = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8

def straight_high(sorted_ranks: list[int]) -> int:
    if len(sorted_ranks) != HAND_SIZE:
        raise ValueError("length of sorted ranks list not equal to 5")
    if sorted_ranks == WHEEL:
        return 5
    elif len(set(sorted_ranks)) == HAND_SIZE and sorted_ranks[0] - sorted_ranks[-1] == HAND_SIZE - 1:
        return sorted_ranks[0]
    else:
        return 0


def score_five(cards: list[Card]) -> tuple[int, ...]:
    ranks = [card.rank for card in cards]
    sorted_ranks = sorted(ranks, reverse=True)
    counts = Counter(sorted_ranks).most_common()
    pattern = [count for _, count in counts]
    by_count = [rank for rank, _ in counts]
    is_flush = len({card.suit for card in cards}) == 1
    high = straight_high(sorted_ranks)

    if is_flush and high:
        return (HandType.STRAIGHT_FLUSH, high)
    elif pattern == [4,1]:
        return (HandType.FOUR_OF_A_KIND,) + tuple(by_count)
    elif pattern == [3,2]:
        return (HandType.FULL_HOUSE,) + tuple(by_count)
    elif is_flush:
        return (HandType.FLUSH,) + tuple(sorted_ranks)
    elif high:
        return (HandType.STRAIGHT, high)
    elif pattern == [3, 1, 1]:
        return (HandType.THREE_OF_A_KIND,) + tuple(by_count)
    elif pattern == [2, 2, 1]:
        return (HandType.TWO_PAIR,) + tuple(by_count)
    elif pattern == [2, 1, 1, 1]:
        return (HandType.PAIR,) + tuple(by_count)
    else: # HIGH CARD
        return (HandType.HIGH_CARD,) + tuple(sorted_ranks)


def score_best(cards: list[Card]) -> tuple[int, ...]:
    scores: list[tuple[int, ...]] = []
    for combo in combinations(cards, HAND_SIZE):
        hand = list(combo)
        scores.append(score_five(hand))
    return max(scores)
