# def simulate( ...., rounds.....)
#  wpl = {    }
# .
# .
# .
# .
# .
# wpl[14] = [wins_14, push_14, loss_14]

# return wpl


# CS 362 / Assignment 1 - Blackjack Simulation (Basic Python Version)
# ---------------------------------------------------------------
# Simplified blackjack for CS 362:
# - One player vs dealer
# - Suits ignored; J/Q/K = 10; Ace = 11 (always)
# - Sampling WITH replacement (each rank has probability 1/13)
# - Dealer holds at 17+
# - Player strategy: hold threshold in [14..21]
#
# Required function:
#   simulate(rounds=100, verbosity=0) -> dict mapping hold_value to [win_frac, push_frac, loss_frac]
#
# Verbosity:
#   0 - silent
#   1 - print final hands and outcome per round
#   2 - print initial hands, each draw, and outcome (verbose trace)
#
# Note on edge case (per spec):
# - If the player busts (> 21), we count it as a LOSS immediately and the dealer does not draw further.
#   This means scenarios where both could bust are still counted as a LOSS for the player.
#
# Implementation avoids shorthand: no list comprehensions, no generator expressions, no f-strings,
# and uses simple loops and string concatenation.

import random

RANKS = ['2','3','4','5','6','7','8','9','10','J','Q','K','A']

def draw_card():
    """Sample a rank with replacement. All ranks equally likely (1/13)."""
    return random.choice(RANKS)

def card_value(rank):
    """Return the CS 362 value for a rank (Ace always 11)."""
    if rank == 'J' or rank == 'Q' or rank == 'K':
        return 10
    if rank == 'A':
        return 11
    return int(rank)

def hand_value(hand):
    """Sum of card values (Ace fixed at 11 for CS 362)."""
    total = 0
    i = 0
    while i < len(hand):
        total = total + card_value(hand[i])
        i = i + 1
    return total

def format_hand(hand):
    """Return a string like [5][K][A]."""
    s = ""
    i = 0
    while i < len(hand):
        s = s + "[" + str(hand[i]) + "]"
        i = i + 1
    return s

def deal_initial_alternate():
    """Deal two cards each, alternately: P, D, P, D (sampling with replacement)."""
    player = []
    dealer = []
    player.append(draw_card())
    dealer.append(draw_card())
    player.append(draw_card())
    dealer.append(draw_card())
    return player, dealer

def play_player(hand, hold_value, verbosity):
    """Player hits until total >= hold_value or busts (>21). Returns (hand, busted_bool)."""
    if verbosity >= 2:
        print("  Player initial: " + format_hand(hand) + " (total " + str(hand_value(hand)) + ")")
    while hand_value(hand) < hold_value:
        card = draw_card()
        hand.append(card)
        if verbosity >= 2:
            print("  Player draws: [" + str(card) + "] -> " + format_hand(hand) + " (total " + str(hand_value(hand)) + ")")
        if hand_value(hand) > 21:
            if verbosity >= 2:
                print("  Player busts at " + str(hand_value(hand)))
            return hand, True
    return hand, False

def play_dealer(hand, player_busted, verbosity):
    """Dealer hits while total <= 16, unless player already busted (then dealer stands)."""
    if verbosity >= 2:
        print("  Dealer initial: " + format_hand(hand) + " (total " + str(hand_value(hand)) + ")")
    if player_busted:
        return hand, hand_value(hand) > 21
    while hand_value(hand) <= 16:
        card = draw_card()
        hand.append(card)
        if verbosity >= 2:
            print("  Dealer draws: [" + str(card) + "] -> " + format_hand(hand) + " (total " + str(hand_value(hand)) + ")")
        if hand_value(hand) > 21:
            if verbosity >= 2:
                print("  Dealer busts at " + str(hand_value(hand)))
            return hand, True
    return hand, hand_value(hand) > 21

def determine_outcome(player_total, dealer_total, player_busted, dealer_busted):
    """Return 'win' | 'push' | 'loss' from the player's perspective."""
    if player_busted:
        return 'loss'
    if dealer_busted:
        return 'win'
    if player_total > dealer_total:
        return 'win'
    if player_total < dealer_total:
        return 'loss'
    return 'push'

def simulate(rounds=100, verbosity=0):
    """
    Run simulation for hold thresholds 14..21 (inclusive).
    Returns: {hold_value: [win_frac, push_frac, loss_frac]}
    """
    results = {}
    hold = 14
    while hold <= 21:
        wins = 0
        pushes = 0
        losses = 0

        r = 0
        while r < rounds:
            player, dealer = deal_initial_alternate()
            if verbosity >= 2:
                print("\n[hold=" + str(hold) + "] Round " + str(r + 1))

            p_hand, p_bust = play_player(player, hold, verbosity)
            d_hand, d_bust = play_dealer(dealer, p_bust, verbosity)

            p_total = hand_value(p_hand)
            d_total = hand_value(d_hand)

            result = determine_outcome(p_total, d_total, p_bust, d_bust)
            if result == 'win':
                wins = wins + 1
            elif result == 'push':
                pushes = pushes + 1
            else:
                losses = losses + 1

            if verbosity >= 1:
                print("[hold=" + str(hold) + "] Player has: " + format_hand(p_hand))
                print("[hold=" + str(hold) + "] Dealer has: " + format_hand(d_hand))
                print("[hold=" + str(hold) + "] Outcome = " + result.capitalize())

            r = r + 1

        total = wins + pushes + losses
        if total == 0:
            win_frac = 0.0
            push_frac = 0.0
            loss_frac = 0.0
        else:
            win_frac = float(wins) / float(total)
            push_frac = float(pushes) / float(total)
            loss_frac = float(losses) / float(total)

        results[hold] = [win_frac, push_frac, loss_frac]

        hold = hold + 1

    return results

def best_hold(results):
    """Return (hold_value, win_fraction) that maximizes win fraction; tie-break by lower hold."""
    best_h = None
    best_win = -1.0

    h = 14
    while h <= 21:
        if h in results:
            row = results[h]
            win_frac = row[0]
            if win_frac > best_win:
                best_win = win_frac
                best_h = h
        h = h + 1

    return best_h, best_win

if __name__ == "__main__":
    # Small demo run; change rounds as needed.
    res = simulate(rounds=500, verbosity=0)
    bh, wf = best_hold(res)

    print("Hold -> [win, push, loss] fractions")
    h = 14
    while h <= 21:
        row = res[h]
        print(str(h) + ": " + str(row))
        h = h + 1

    print("\nRecommended hold (by win rate): " + str(bh) + " (win fraction ~ " + str(round(wf, 4)) + ")")
