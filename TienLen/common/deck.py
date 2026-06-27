import random
from common.card import Card

SUITS = ['♠', '♣', '♦', '♥']
VALUES = ['3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A', '2']

def create_deck():
    """Tạo bộ bài 52 lá."""
    return [Card(v, s) for v in VALUES for s in SUITS]

def shuffle_deck(deck):
    """Trộn bài ngẫu nhiên."""
    random.shuffle(deck)
    return deck

def deal_hands(deck, num_hands=4, cards_per_hand=13):
    """Chia bài cho người chơi."""
    hands = []
    for i in range(num_hands):
        start = i * cards_per_hand
        end = start + cards_per_hand
        hands.append(deck[start:end])
    return hands
