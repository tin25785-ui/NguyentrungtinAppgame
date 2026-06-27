from tienlen import rules
import random
from common import settings

def get_bot_move(hand, played_cards, last_player_index, bot_index, is_first_move=False):
    """
    Tìm nước đi tốt nhất cho bot (đơn giản là tìm bộ nhỏ nhất có thể đánh).
    """
    possible_moves = [] # Initialize here to accumulate all moves

    hand = rules.sort_cards(hand)
    
    is_starting_new_round = not played_cards or last_player_index == bot_index or last_player_index == -1
    target_combo_info = (None, None, 0)
    if not is_starting_new_round:
        target_combo_info = rules.get_combination_info(played_cards)

    # Helper để kiểm tra bộ bài có phải hàng đặc biệt để chặt tự do không
    def is_free_cut(combo_type):
        return combo_type in [rules.FOUR_PAIR_STRAIGHT, rules.FIVE_PAIR_STRAIGHT]

    # Tìm các đôi thông (3, 4, 5 đôi)
    value_groups = {}
    for card in hand:
        v = rules.get_card_value_only(card)
        if v != '2': # Đôi thông không tính heo
            if v not in value_groups: value_groups[v] = []
            value_groups[v].append(card)
    
    pair_values = sorted([v for v in value_groups if len(value_groups[v]) >= 2], 
                         key=lambda v: rules.VALUES.index(v))
    
    for length in [5, 4, 3]:
        for i in range(len(pair_values) - length + 1):
            sub_vals = pair_values[i:i+length]
            indices = [rules.VALUES.index(v) for v in sub_vals]
            if indices == list(range(indices[0], indices[0] + length)):
                combo = []
                for v in sub_vals: combo.extend(value_groups[v][:2])
                combo_info = rules.get_combination_info(combo)
                if (is_starting_new_round or rules.compare_combinations(combo_info, target_combo_info)) and \
                   (not is_first_move or any(c.id == "3♠" for c in combo)):
                    possible_moves.append((combo, combo_info))

    # Tìm các lá lẻ
    for card in hand:
        combo = [card]
        combo_info = rules.get_combination_info(combo)
        if (is_starting_new_round or rules.compare_combinations(combo_info, target_combo_info)) and \
           (not is_first_move or any(c.id == "3♠" for c in combo)):
            possible_moves.append((combo, combo_info))

    # Tìm các đôi
    for i in range(len(hand) - 1):
        if rules.get_card_value_only(hand[i]) == rules.get_card_value_only(hand[i+1]):
            combo = [hand[i], hand[i+1]]
            combo_info = rules.get_combination_info(combo)
            if (is_starting_new_round or rules.compare_combinations(combo_info, target_combo_info)) and \
               (not is_first_move or any(c.id == "3♠" for c in combo)):
                possible_moves.append((combo, combo_info))

    # Tìm các bộ ba
    for i in range(len(hand) - 2):
        if rules.get_card_value_only(hand[i]) == rules.get_card_value_only(hand[i+1]) == rules.get_card_value_only(hand[i+2]):
            combo = [hand[i], hand[i+1], hand[i+2]]
            combo_info = rules.get_combination_info(combo)
            if (is_starting_new_round or rules.compare_combinations(combo_info, target_combo_info)) and \
               (not is_first_move or any(c.id == "3♠" for c in combo)):
                possible_moves.append((combo, combo_info))

    # Tìm tứ quý
    for i in range(len(hand) - 3):
        if rules.get_card_value_only(hand[i]) == rules.get_card_value_only(hand[i+1]) == \
           rules.get_card_value_only(hand[i+2]) == rules.get_card_value_only(hand[i+3]):
            combo = [hand[i], hand[i+1], hand[i+2], hand[i+3]]
            combo_info = rules.get_combination_info(combo)
            if (is_starting_new_round or rules.compare_combinations(combo_info, target_combo_info)) and \
               (not is_first_move or any(c.id == "3♠" for c in combo)):
                possible_moves.append((combo, combo_info))

    # Tìm các sảnh (độ dài từ 3 trở lên)
    for length in range(3, len(hand) + 1):
        for i in range(len(hand) - length + 1):
            potential_straight_cards = hand[i : i + length]
            combo_info = rules.get_combination_info(potential_straight_cards)
            
            # Kiểm tra nếu là Sảnh. Nếu ván bài đang đánh là Sảnh, độ dài sảnh chọn phải bằng độ dài sảnh trên bàn
            if combo_info[0] == rules.STRAIGHT:
                if not is_starting_new_round and target_combo_info[0] == rules.STRAIGHT:
                    if combo_info[2] != target_combo_info[2]:
                        continue
                        
                if (is_starting_new_round or rules.compare_combinations(combo_info, target_combo_info)) and \
                   (not is_first_move or any(c.id == "3♠" for c in potential_straight_cards)):
                    possible_moves.append((potential_straight_cards, combo_info))

    # Sắp xếp các nước đi: ưu tiên loại bộ nhỏ, sau đó đến giá trị bài nhỏ
    possible_moves.sort(key=lambda x: (x[1][0], x[1][1]))

    if possible_moves:
        if settings.BOT_DIFFICULTY == "EASY":
            return random.choice(possible_moves)[0]
        else:
            return possible_moves[0][0]
    return None
