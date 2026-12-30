from collections import Counter

from engine.card import Card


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
