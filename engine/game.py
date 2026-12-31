from dataclasses import dataclass, field

from engine.card import Card

@dataclass
class Player:
    name: str
    stack: int
    hole: list[Card] = field(default_factory=list)
    bet: int = 0
    folded: bool = False

    def place_bet(self, amount: int) -> None:
        if amount <= 0 or amount > self.stack:
            raise ValueError("invalid betting amount")
        self.stack -= amount
        self.bet += amount
