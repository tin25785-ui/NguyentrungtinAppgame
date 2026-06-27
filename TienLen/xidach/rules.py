from common import deck

# Các loại bài đặc biệt trong Xì Dách
XI_BANG = 1 # 2 lá A
XI_DACH = 2 # 1 lá A và 1 lá 10, J, Q, K
NGU_LINH = 3 # 5 lá, điểm <= 21
NORMAL = 4 # Bình thường (<= 21)
QUAC = 5 # Quắc (> 21)

def get_card_value(card):
    """Lấy giá trị của một lá bài (không tính Ách)"""
    if card.value in ['J', 'Q', 'K']:
        return 10
    elif card.value == 'A':
        return 1 # Ách sẽ được xử lý logic riêng
    else:
        return int(card.value)

def calculate_score(hand):
    """
    Tính điểm tối ưu nhất cho bộ bài Xì Dách.
    Ách (A) có thể tính là 1, 10, hoặc 11.
    Tự động chọn điểm cao nhất mà không bị Quắc (<=21).
    Nếu chỉ có 2 hoặc 3 lá, A có thể là 10, 11, 1.
    Nếu từ 4 lá trở lên, A chỉ được tính là 1.
    """
    base_score = 0
    ace_count = 0

    for card in hand:
        if card.value == 'A':
            ace_count += 1
        else:
            base_score += get_card_value(card)

    if ace_count == 0:
        return base_score

    # Logic tính Ách
    best_score = base_score + ace_count # Tính tất cả A là 1 trước

    if len(hand) <= 3:
        # Nếu có từ 1-3 lá, A có thể linh hoạt là 10 hoặc 11
        # Thử nâng 1 con A lên thành 10 hoặc 11
        for a_val in [11, 10]:
            test_score = base_score + a_val + (ace_count - 1) * 1 # 1 lá A là a_val, các lá khác là 1
            if test_score <= 21 and test_score > best_score:
                best_score = test_score
                
    return best_score

def get_hand_type(hand):
    """
    Đánh giá hạng của bộ bài.
    Trả về: (Loại bài, Điểm số)
    """
    num_cards = len(hand)
    score = calculate_score(hand)

    if num_cards == 2:
        aces = sum(1 for c in hand if c.value == 'A')
        tens = sum(1 for c in hand if c.value in ['10', 'J', 'Q', 'K'])
        
        if aces == 2:
            return XI_BANG, 21 # Xì bàng mạnh nhất
        elif aces == 1 and tens == 1:
            return XI_DACH, 21

    if score > 21:
        return QUAC, score

    if num_cards == 5 and score <= 21:
        return NGU_LINH, score

    return NORMAL, score

def compare_hands(player_hand, dealer_hand):
    """
    So sánh bài giữa nhà con và nhà cái.
    Trả về:
      1 nếu Nhà con thắng
     -1 nếu Nhà cái thắng
      0 nếu Hòa
    """
    p_type, p_score = get_hand_type(player_hand)
    d_type, d_score = get_hand_type(dealer_hand)

    # 1. So sánh Xì Bàng
    if p_type == XI_BANG and d_type == XI_BANG: return 0
    if p_type == XI_BANG: return 1
    if d_type == XI_BANG: return -1

    # 2. So sánh Xì Dách
    if p_type == XI_DACH and d_type == XI_DACH: return 0
    if p_type == XI_DACH: return 1
    if d_type == XI_DACH: return -1

    # 3. So sánh Ngũ Linh
    if p_type == NGU_LINH and d_type == NGU_LINH:
        if p_score < d_score: return 1 # Ngũ linh điểm nhỏ hơn thì thắng
        if p_score == d_score: return 0 # Bằng điểm -> Hòa
        return -1 
        
    if p_type == NGU_LINH:
        return 1 # Ngũ Linh luôn thắng các bài từ Bình thường đến Quắc
        
    if d_type == NGU_LINH:
        return -1

    # 4. So sánh Quắc
    if p_type == QUAC and d_type == QUAC:
        return 0 # Cả hai cùng quắc -> Hòa (không ai mất tiền)
        
    if p_type == QUAC: return -1 # Chỉ mình người chơi Quắc -> Thua
    
    if d_type == QUAC: return 1 # Người chơi chưa Quắc mà Nhà cái Quắc -> Người chơi thắng

    # 5. So sánh Bình thường (Cả 2 cùng không Quắc)
    if p_type == NORMAL and d_type == NORMAL:
        if p_score > d_score: return 1
        if p_score == d_score: return 0 # Bằng điểm -> Hòa
        return -1 # Nhỏ hơn -> Nhà cái thắng

    return -1

def get_hand_name(hand_type, score):
    """Trả về chuỗi hiển thị tên bộ bài"""
    if hand_type == XI_BANG: return "Xì Bàng"
    if hand_type == XI_DACH: return "Xì Dách"
    if hand_type == NGU_LINH: return f"Ngũ Linh ({score})"
    if hand_type == QUAC: return f"Quắc ({score})"
    return f"{score} Điểm"
