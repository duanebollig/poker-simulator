from dataclasses import dataclass
import random


RANKS = range(2, 15)
SUITS = ("c", "d", "h", "s")

@dataclass(frozen=True)
class Card:
    rank: int
    suit: str

    def __post_init__(self) -> None:
        if self.rank not in RANKS:
            raise ValueError(f"invalid rank: {self.rank}")
        if self.suit not in SUITS:
            raise ValueError(f"invalid suit: {self.suit}")

class Deck:
    def __init__(self, seed: int | None = None) -> None:
        self.cards: list[Card] = []
        for s in SUITS:
            for r in RANKS:
                self.cards.append(Card(r, s))

        self.rng = random.Random(seed)
        self.rng.shuffle(self.cards)

    def draw(self, n: int = 1) -> list[Card]:
        if n > len(self.cards):
            raise ValueError("number of draws > number of cards left")
        if n <= 0:
            raise ValueError("invalid number of draws (<= 0)")

        return [self.cards.pop() for _ in range(n)]

if __name__ == "__main__":
    deck = Deck(seed=1)
    print(deck.draw(5))
    print(len(deck.cards))
