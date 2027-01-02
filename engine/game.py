from dataclasses import dataclass, field
from enum import Enum, IntEnum

from engine.card import Card, Deck
from engine.evaluator import score_best

SMALL_BLIND_MIN = 1
BIG_BLIND_MIN = SMALL_BLIND_MIN * 2
BUTTON_STARTING_INDEX = 0

@dataclass
class Player:
    name: str
    stack: int
    hole: list[Card] = field(default_factory=list)
    bet: int = 0
    folded: bool = False
    acted: bool = False

    def place_bet(self, amount: int) -> None:
        if amount <= 0 or amount > self.stack:
            raise ValueError("invalid betting amount")
        self.stack -= amount
        self.bet += amount

class Action(Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    RAISE = "raise"

class Street(IntEnum):
    PREFLOP = 0
    FLOP = 3
    TURN = 4
    RIVER = 5

class Game:
    def __init__(self, players: list[Player], small_blind: int = SMALL_BLIND_MIN, big_blind: int = BIG_BLIND_MIN) -> None:
        self.players = players
        self.small_blind = small_blind
        self.big_blind = big_blind
        self.button_index = BUTTON_STARTING_INDEX
        self.board: list[Card] = []
        self.deck = Deck()
        self.pot = 0
        self.turn_index = self.button_index

    def next_index(self, index: int) -> int:
        return (index + 1) % len(self.players)

    def start_hand(self, seed: int | None = None) -> None:
        self.deck = Deck(seed)
        self.board = []
        self.pot = 0
        for player in self.players:
            player.bet = 0
            player.folded = False
            player.hole = self.deck.draw(2)
            player.acted = False

        small = self.button_index
        self.turn_index = small
        big = self.next_index(self.button_index)
        self.players[small].place_bet(min(self.small_blind, self.players[small].stack))
        self.players[big].place_bet(min(self.big_blind, self.players[big].stack))

    def to_call(self, player: Player) -> int:
        return max([p.bet for p in self.players]) - player.bet

    def legal_actions(self, player: Player) -> list[Action]:
        actions = []
        owed = self.to_call(player)
        if owed > 0:
            actions.extend([Action.CALL, Action.FOLD])
        else:
            actions.append(Action.CHECK)

        if player.stack > owed:
            actions.append(Action.RAISE)

        return actions

    def apply_action(self, player: Player, action: Action, raise_by: int = 0) -> None:
        if action not in self.legal_actions(player):
            raise ValueError(f"illegal action for {player.name}")

        if action == Action.FOLD:
            player.folded = True
        elif action == Action.CALL:
            owed = self.to_call(player)
            player.place_bet(min(owed, player.stack))
        elif action == Action.CHECK:
            pass
        elif action == Action.RAISE:
            if raise_by <= 0:
                raise ValueError("invalid raise amount")
            player.place_bet(self.to_call(player) + raise_by)

        player.acted = True
        self.turn_index = self.next_index(self.turn_index)

    def round_over(self) -> bool:
        for player in self.players:
            if player.folded or player.stack == 0:
                continue
            if not player.acted or self.to_call(player) != 0:
                return False
        return True

    def collect_bets(self) -> None:
        matched = min(player.bet for player in self.players)
        for player in self.players:
            self.pot += matched
            player.stack += player.bet - matched
            player.bet = 0
            player.acted = False

    def deal_board(self) -> None:
        street = len(self.board)
        if street == Street.PREFLOP:
            self.board = self.deck.draw(Street.FLOP)
        elif street in (Street.FLOP, Street.TURN):
            self.board.extend(self.deck.draw())
        else:
            raise ValueError("invalid amount of board cards")
        self.turn_index = self.next_index(self.button_index)

    def winners(self) -> list[Player]:
        not_folded = [player for player in self.players if not player.folded]
        if len(not_folded) == 1:
            return not_folded
        scores = [score_best(player.hole + self.board) for player in not_folded]
        best = max(scores)
        return [player for player, score in zip(not_folded, scores) if score == best]

    def payout(self) -> None:
        winners = self.winners()
        for player in winners:
            player.stack += self.pot // len(winners)
        winners[0].stack += self.pot % len(winners)
        self.pot = 0

    def current_player(self) -> Player:
        return self.players[self.turn_index]

    def hand_over(self) -> bool:
        not_folded = [player for player in self.players if not player.folded]
        return len(not_folded) == 1 or (len(self.board) == Street.RIVER and self.round_over())

    def move_button(self) -> None:
        self.button_index = self.next_index(self.button_index)
