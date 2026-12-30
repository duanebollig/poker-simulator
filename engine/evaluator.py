from collections import Counter

from engine.card import Card


def straight_high(sorted_ranks: list[int]) -> int:
    if len(sorted_ranks) != 5:
        raise ValueError("length of sorted ranks list not equal to 5")
    if sorted_ranks == [14, 5, 4, 3, 2]:
        return 5
    elif len(set(sorted_ranks)) == 5 and sorted_ranks[0] - sorted_ranks[4] == 4:
        return sorted_ranks[0]
    else:
        return 0

def score_five(cards: list[Card]) -> tuple[int, ...]:
    ranks = [card.rank for card in cards]
    sorted_ranks = sorted(ranks, reverse=True)
    counts = Counter(sorted_ranks).most_common()
    pattern = [count for _, count in counts]
    by_count = [rank for rank, _ in counts]

    if pattern == [4,1]:
        return (7,) + tuple(by_count)
    elif pattern == [3,2]:
        return (6,) + tuple(by_count)
    elif pattern == [3, 1, 1]:
        return (3,) + tuple(by_count)
    elif pattern == [2, 2, 1]:
        return (2,) + tuple(by_count)
    elif pattern == [2, 1, 1, 1]:
        return (1,) + tuple(by_count)
    else:
        return (0,) + tuple(sorted_ranks)
