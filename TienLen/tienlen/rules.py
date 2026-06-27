from common import deck

# Các loại bộ bài
SINGLE = 1
PAIR = 2
TRIPLE = 3
STRAIGHT = 4 # Sảnh
FOUR_OF_A_KIND = 5 # Tứ quý
THREE_PAIR_STRAIGHT = 6 # 3 đôi thông
FOUR_PAIR_STRAIGHT = 7 # 4 đôi thông
FIVE_PAIR_STRAIGHT = 8 # 5 đôi thông

SUITS = deck.SUITS
VALUES = deck.VALUES

def get_card_value_only(card):
    return card.value

def get_numerical_value(card):
    val = card.value
    if val.isdigit(): return int(val)
    elif val == 'J': return 11
    elif val == 'Q': return 12
    elif val == 'K': return 13
    elif val == 'A': return 14 # A có thể cao
    elif val == '2': return 15 # 2 là cao nhất
    return 0

def get_card_rank(card):
    """Tính giá trị của lá bài để so sánh (3 bích thấp nhất, 2 cơ cao nhất)"""
    val = card.value
    suit = card.suit
    return VALUES.index(val) * 4 + SUITS.index(suit)

def sort_cards(cards_list):
    return sorted(cards_list, key=get_card_rank)

def get_combination_info(cards_list):
    """
    Phân tích danh sách bài và trả về loại bộ và hạng chính.
    Trả về (type, main_rank_value) hoặc (None, None) nếu không hợp lệ.
    """
    if not cards_list:
        return None, None, 0

    sorted_cards = sort_cards(cards_list)
    num_cards = len(sorted_cards)

    if num_cards == 1:
        return SINGLE, get_card_rank(sorted_cards[0]), num_cards

    value_counts = {}
    for card in sorted_cards:
        val = get_card_value_only(card)
        value_counts[val] = value_counts.get(val, 0) + 1

    unique_values = sorted(value_counts.keys(), key=lambda v: VALUES.index(v))

    if len(unique_values) == 1:
        if num_cards == 2 and value_counts[unique_values[0]] == 2:
            return PAIR, get_card_rank(sorted_cards[-1]), num_cards
        if num_cards == 3 and value_counts[unique_values[0]] == 3:
            return TRIPLE, get_card_rank(sorted_cards[-1]), num_cards
        if num_cards == 4 and value_counts[unique_values[0]] == 4:
            return FOUR_OF_A_KIND, get_card_rank(sorted_cards[-1]), num_cards

    if num_cards >= 3 and len(unique_values) == num_cards:
        is_straight = True
        for i in range(num_cards - 1):
            if get_card_value_only(sorted_cards[i+1]) == '2' or get_card_value_only(sorted_cards[i]) == '2':
                is_straight = False
                break
            if VALUES.index(get_card_value_only(sorted_cards[i+1])) - VALUES.index(get_card_value_only(sorted_cards[i])) != 1:
                is_straight = False
                break
        if is_straight:
            return STRAIGHT, get_card_rank(sorted_cards[-1]), num_cards

    if num_cards == 6 and len(unique_values) == 3:
        is_3_pair_straight = True
        for val in unique_values:
            if value_counts[val] != 2:
                is_3_pair_straight = False
                break
        if is_3_pair_straight:
            for i in range(len(unique_values) - 1):
                if VALUES.index(unique_values[i+1]) - VALUES.index(unique_values[i]) != 1 or \
                   unique_values[i+1] == '2' or unique_values[i] == '2':
                    is_3_pair_straight = False
                    break
        if is_3_pair_straight:
            return THREE_PAIR_STRAIGHT, get_card_rank(sorted_cards[-1]), num_cards

    if num_cards == 8 and len(unique_values) == 4:
        is_4_pair_straight = True
        for val in unique_values:
            if value_counts[val] != 2:
                is_4_pair_straight = False
                break
        if is_4_pair_straight:
            for i in range(len(unique_values) - 1):
                if VALUES.index(unique_values[i+1]) - VALUES.index(unique_values[i]) != 1 or \
                   unique_values[i+1] == '2' or unique_values[i] == '2':
                    is_4_pair_straight = False
                    break
        if is_4_pair_straight:
            return FOUR_PAIR_STRAIGHT, get_card_rank(sorted_cards[-1]), num_cards

    if num_cards == 10 and len(unique_values) == 5:
        is_5_pair_straight = True
        for val in unique_values:
            if value_counts[val] != 2:
                is_5_pair_straight = False
                break
        if is_5_pair_straight:
            for i in range(len(unique_values) - 1):
                if VALUES.index(unique_values[i+1]) - VALUES.index(unique_values[i]) != 1 or \
                   unique_values[i+1] == '2' or unique_values[i] == '2':
                    is_5_pair_straight = False
                    break
        if is_5_pair_straight:
            return FIVE_PAIR_STRAIGHT, get_card_rank(sorted_cards[-1]), num_cards

    return None, None, 0

def compare_combinations(combo1_info, combo2_info):
    """
    So sánh hai bộ bài. Trả về True nếu combo1 thắng combo2.
    """
    type1, rank1, len1 = combo1_info
    type2, rank2, len2 = combo2_info

    if type1 is None or type2 is None:
        return False

    if type1 == type2:
        if type1 == STRAIGHT and len1 != len2:
            return False
        return rank1 > rank2

    # Kiểm tra heo
    is_heo = (type2 == SINGLE and VALUES[rank2 // 4] == '2')
    is_pair_heo = (type2 == PAIR and VALUES[rank2 // 4] == '2')
    is_triple_heo = (type2 == TRIPLE and VALUES[rank2 // 4] == '2')

    # Logic chặt 3 đôi thông: chặt 1 heo, 3 đôi thông nhỏ hơn
    if type1 == THREE_PAIR_STRAIGHT:
        return is_heo

    # Logic chặt Tứ quý: chặt 1 heo, đôi heo, 3 đôi thông, tứ quý nhỏ hơn
    if type1 == FOUR_OF_A_KIND:
        return is_heo or is_pair_heo or type2 == THREE_PAIR_STRAIGHT

    # Logic chặt 4 đôi thông: chặt 1 heo, đôi heo, 3 đôi thông, tứ quý, 4 đôi thông nhỏ hơn
    if type1 == FOUR_PAIR_STRAIGHT:
        return is_heo or is_pair_heo or is_triple_heo or type2 in [THREE_PAIR_STRAIGHT, FOUR_OF_A_KIND]

    # Logic chặt 5 đôi thông: chặt 1, 2, 3 heo, 3 đôi thông, 4 đôi thông, tứ quý...
    if type1 == FIVE_PAIR_STRAIGHT:
        return is_heo or is_pair_heo or is_triple_heo or type2 in [THREE_PAIR_STRAIGHT, FOUR_PAIR_STRAIGHT, FOUR_OF_A_KIND]

    return False

def is_valid_move(selected, last_played, is_first_move=False):
    """
    Kiểm tra xem nước đi có hợp lệ so với bộ bài trước đó không.
    """
    if not selected:
        return False

    # Luật ván khởi đầu: Phải có 3 bích
    if is_first_move and not any(c.id == "3♠" for c in selected):
        return False

    selected_info = get_combination_info(selected)
    selected_type, _, _ = selected_info

    if selected_type is None:
        return False

    if not last_played:
        return True

    last_played_info = get_combination_info(last_played)
    last_played_type, _, _ = last_played_info

    if last_played_type is None:
        return True

    return compare_combinations(selected_info, last_played_info)

def check_instant_win(hand, is_first_game=False):
    """
    Kiểm tra các trường hợp tới trắng.
    """
    sorted_hand = sort_cards(hand)
    values = [get_card_value_only(c) for c in sorted_hand]
    value_counts = {v: values.count(v) for v in set(values)}
    
    # 1. Tứ quý heo (Luôn thắng)
    if value_counts.get('2') == 4:
        return "TỨ QUÝ HEO (TỚI TRẮNG)"
    
    # 2. Sảnh rồng (3-A)
    is_dragon = True
    for v in ['3','4','5','6','7','8','9','10','J','Q','K','A']:
        if v not in values:
            is_dragon = False
            break
    if is_dragon: return "SẢNH RỒNG (TỚI TRẮNG)"

    # 3. 6 đôi bất kỳ
    pairs = 0
    for count in value_counts.values():
        pairs += count // 2
    if pairs >= 6: return "6 ĐÔI (TỚI TRẮNG)"

    # 4. Đồng chất (Cùng màu) - đơn giản hóa bằng check suit
    hearts_diamonds = sum(1 for c in sorted_hand if c.is_red())
    spades_clubs = sum(1 for c in sorted_hand if not c.is_red())
    if hearts_diamonds == 13 or spades_clubs == 13:
        return "ĐỒNG MÀU (TỚI TRẮNG)"

    # 5. 5 đôi thông (5 cặp liên tiếp)
    pair_indices = sorted([VALUES.index(v) for v, count in value_counts.items() if count >= 2])
    if len(pair_indices) >= 5:
        max_seq = 1
        curr_seq = 1
        for i in range(len(pair_indices) - 1):
            if pair_indices[i+1] - pair_indices[i] == 1:
                curr_seq += 1
            else:
                curr_seq = 1
            max_seq = max(max_seq, curr_seq)
        if max_seq >= 5:
            return "5 ĐÔI THÔNG (TỚI TRẮNG)"

    # 6. 2 tứ quý
    four_kinds = sum(1 for v in value_counts if value_counts[v] == 4)
    if four_kinds >= 2:
        return "2 TỨ QUÝ (TỚI TRẮNG)"

    if is_first_game:
        # Tứ quý 3
        if value_counts.get('3') == 4: return "TỨ QUÝ 3 (TỚI TRẮNG)"
        # 3 đôi thông có 3 bích (đã sort nên check 3 lá đầu)
        combo_type, _, _ = get_combination_info(sorted_hand[:6])
        if combo_type == THREE_PAIR_STRAIGHT and "3♠" in sorted_hand[:6]:
            return "3 ĐÔI THÔNG CÓ 3♠ (TỚI TRẮNG)"
            
    return None
