import pytest
from engine.game import Player, Game, Action
from engine.card import Card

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

def test_to_call():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    assert game.to_call(me) == 1
    assert game.to_call(bot) == 0

    me.place_bet(1)
    assert game.to_call(me) == 0

def test_actions_when_owing():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    assert set(game.legal_actions(me)) == {Action.FOLD, Action.CALL, Action.RAISE}

def test_actions_when_even():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    me.place_bet(1)
    assert set(game.legal_actions(bot)) == {Action.CHECK, Action.RAISE}

def test_cannot_raise_when_short():
    game = Game([Player("me", 2), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    assert set(game.legal_actions(me)) == {Action.FOLD, Action.CALL}

def test_fold():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    game.apply_action(me, Action.FOLD)
    assert me.folded

def test_call_then_check():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    assert (me.stack, me.bet) == (98, 2)
    game.apply_action(bot, Action.CHECK)
    assert (bot.stack, bot.bet) == (98, 2)

def test_call_all_in_when_short():
    game = Game([Player("me", 10), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    bot.place_bet(50)
    game.apply_action(me, Action.CALL)
    assert (me.stack, me.bet) == (0, 10)

def test_short_blind_goes_all_in():
    game = Game([Player("me", 100), Player("bot", 1)])
    game.start_hand(seed=1)
    me, bot = game.players
    assert (bot.stack, bot.bet) == (0, 1)

def test_illegal_action():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    with pytest.raises(ValueError):
        game.apply_action(me, Action.CHECK)

def test_raise():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.RAISE, raise_by=2)
    assert (me.stack, me.bet) == (96, 4)
    assert game.to_call(bot) == 2

def test_raise_needs_amount():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    with pytest.raises(ValueError):
        game.apply_action(me, Action.RAISE)

def test_negative_raise_amount_throws():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    with pytest.raises(ValueError):
        game.apply_action(me, Action.RAISE, -1)

def test_round_over_after_call_and_check():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    assert not game.round_over()
    game.apply_action(bot, Action.CHECK)
    assert game.round_over()

def test_raise_keeps_round_going():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    game.apply_action(bot, Action.RAISE, raise_by=5)
    assert not game.round_over()
    game.apply_action(me, Action.CALL)
    assert game.round_over()

def test_round_over_when_all_in():
    game = Game([Player("me", 10), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    game.apply_action(bot, Action.RAISE, raise_by=20)
    game.apply_action(me, Action.CALL)
    assert me.stack == 0
    assert game.round_over()

def test_collect_bets():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    game.apply_action(bot, Action.CHECK)
    game.collect_bets()
    assert game.pot == 4
    assert me.bet == bot.bet == 0
    assert not me.acted and not bot.acted
    assert me.stack + bot.stack + game.pot == 200

def test_collect_bets_returns_extra():
    game = Game([Player("me", 10), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    game.apply_action(bot, Action.RAISE, raise_by=50)
    game.apply_action(me, Action.CALL)
    game.collect_bets()
    assert game.pot == 20
    assert me.stack == 0
    assert bot.stack == 90

def test_deal_board():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    game.deal_board()
    assert len(game.board) == 3
    game.deal_board()
    assert len(game.board) == 4
    game.deal_board()
    assert len(game.board) == 5
    assert len(game.deck.cards) == 43

def test_deal_board_when_full():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    for _ in range(3):
        game.deal_board()
    with pytest.raises(ValueError):
        game.deal_board()

def test_winner_by_fold():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.FOLD)
    assert game.winners() == [bot]

def test_winner_at_showdown():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    me.hole = [Card(14, "s"), Card(14, "h")]
    bot.hole = [Card(13, "s"), Card(13, "h")]
    game.board = [Card(2, "c"), Card(7, "d"), Card(9, "h"), Card(11, "s"), Card(3, "c")]
    assert game.winners() == [me]

def test_tie():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    me.hole = [Card(2, "c"), Card(3, "d")]
    bot.hole = [Card(4, "c"), Card(5, "d")]
    game.board = [Card(r, "s") for r in range(10, 15)]
    assert game.winners() == [me, bot]

def test_payout_single_winner():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.FOLD)
    game.collect_bets()
    game.payout()
    assert game.pot == 0
    assert (me.stack, bot.stack) == (99, 101)

def test_payout_tie():
    game = Game([Player("me", 100), Player("bot", 100)])
    me, bot = game.players
    me.hole = [Card(2, "c"), Card(3, "d")]
    bot.hole = [Card(4, "c"), Card(5, "d")]
    game.board = [Card(r, "s") for r in range(10, 15)]
    game.pot = 20
    game.payout()
    assert game.pot == 0
    assert (me.stack, bot.stack) == (110, 110)

def test_payout_odd_pot():
    game = Game([Player("me", 100), Player("bot", 100)])
    me, bot = game.players
    me.hole = [Card(2, "c"), Card(3, "d")]
    bot.hole = [Card(4, "c"), Card(5, "d")]
    game.board = [Card(r, "s") for r in range(10, 15)]
    game.pot = 5
    game.payout()
    assert game.pot == 0
    assert me.stack + bot.stack == 205
    assert sorted([me.stack, bot.stack]) == [102, 103]

def test_turn_order():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    assert game.current_player() is me
    game.apply_action(me, Action.CALL)
    assert game.current_player() is bot
    game.apply_action(bot, Action.CHECK)
    game.collect_bets()
    game.deal_board()
    assert game.current_player() is bot

def test_turn_returns_after_raise():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    game.apply_action(bot, Action.RAISE, raise_by=2)
    assert game.current_player() is me

def test_hand_over_by_fold():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    assert not game.hand_over()
    game.apply_action(me, Action.FOLD)
    assert game.hand_over()

def test_hand_over_after_river():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.CALL)
    game.apply_action(bot, Action.CHECK)
    for _ in range(3):
        assert not game.hand_over()
        game.collect_bets()
        game.deal_board()
        game.apply_action(bot, Action.CHECK)
        game.apply_action(me, Action.CHECK)
    assert game.hand_over()

def test_move_button_swaps_blinds():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.move_button()
    game.start_hand(seed=1)
    me, bot = game.players
    assert (me.bet, bot.bet) == (2, 1)
    assert game.current_player() is bot

def test_min_raise():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    with pytest.raises(ValueError):
        game.apply_action(me, Action.RAISE, raise_by=1)
    game.apply_action(me, Action.RAISE, raise_by=10)
    with pytest.raises(ValueError):
        game.apply_action(bot, Action.RAISE, raise_by=5)
    game.apply_action(bot, Action.RAISE, raise_by=10)
    assert bot.bet == 22

def test_min_raise_resets_each_street():
    game = Game([Player("me", 100), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.RAISE, raise_by=10)
    game.apply_action(bot, Action.CALL)
    game.collect_bets()
    game.deal_board()
    game.apply_action(bot, Action.RAISE, raise_by=2)
    assert bot.bet == 2

def test_all_in_raise_can_be_small():
    game = Game([Player("me", 3), Player("bot", 100)])
    game.start_hand(seed=1)
    me = game.players[0]
    game.apply_action(me, Action.RAISE, raise_by=1)
    assert (me.stack, me.bet) == (0, 3)

def test_no_betting_after_all_in():
    game = Game([Player("me", 10), Player("bot", 100)])
    game.start_hand(seed=1)
    me, bot = game.players
    game.apply_action(me, Action.RAISE, raise_by=8)    # all-in
    assert not game.round_over()    # bot still owes 8
    game.apply_action(bot, Action.CALL)
    game.collect_bets()
    game.deal_board()
    assert game.round_over()        # nobody left to bet against
