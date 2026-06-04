import json
import os
import rules

SCORE_FILE = "scores.json"
PLAYER_DATA_FILE = "player_data.json"

def load_all_player_scores():
    """Tải toàn bộ dữ liệu điểm số của tất cả người chơi từ file json."""
    if not os.path.exists(SCORE_FILE):
        return {}
    try:
        with open(SCORE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                return {k: v for k, v in data.items() if isinstance(v, int)} # Chỉ lấy tên và điểm cá nhân
            return {} # Fallback if file content is not a dict
    except:
        return {}

def load_player_scores(name):
    """Tải điểm số cá nhân của một người chơi cụ thể từ file json."""
    all_scores = load_all_player_scores()
    return all_scores.get(name, 0) # Điểm khởi đầu là 0 nếu tên mới

def save_player_scores(name, score):
    """Lưu điểm số cá nhân của người chơi vào file json."""
    all_scores = load_all_player_scores()
    all_scores[name] = score
    with open(SCORE_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_scores, f, ensure_ascii=False)

def load_current_player_name():
    """Tải tên người chơi hiện tại từ file json."""
    if os.path.exists(PLAYER_DATA_FILE):
        try:
            with open(PLAYER_DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                loaded_name = data.get("name", "BẠN").strip().upper()
                if loaded_name: return loaded_name
        except Exception as e:
            print(f"WARNING: Error loading player name from {PLAYER_DATA_FILE}: {e}")
    return "BẠN" # Default if file not found, corrupted, or empty name

def save_current_player_name(name):
    """Lưu tên người chơi hiện tại vào file json."""
    cleaned_name = name.strip().upper()
    if not cleaned_name: cleaned_name = "BẠN"
    data = {"name": cleaned_name}
    with open(PLAYER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)

def calculate_penalty(hand):
    """
    Tính toán tổng điểm phạt dựa trên bài còn trên tay:
    Heo đen = 1/2 cược (0.5), Heo đỏ = 1 cược, 
    3 đôi thông = 20, Tứ quý = 10, 4 đôi thông = 30.
    """
    penalty = len(hand) # Mỗi lá bài còn lại tính là 1 điểm cơ bản
    values = [rules.get_card_value_only(c) for c in hand]
    value_counts = {v: values.count(v) for v in set(values)}

    # Kiểm tra Tứ quý và Heo
    for card in hand:
        if card.value == '2':
            if card.suit in ['♠', '♣']: penalty += 5  # Heo đen (giả định cược cơ sở là 10)
            else: penalty += 10 # Heo đỏ
    
    for v in value_counts:
        if value_counts[v] == 4:
            penalty += 10 # Phạt Tứ quý

    # Kiểm tra Đôi thông (Tìm các cặp liên tiếp)
    unique_vals = sorted(value_counts.keys(), key=lambda v: rules.VALUES.index(v))
    pair_vals = [v for v in unique_vals if value_counts[v] >= 2 and v != '2']
    
    if len(pair_vals) >= 3:
        # Kiểm tra 4 đôi thông trước
        for i in range(len(pair_vals) - 3):
            idx = [rules.VALUES.index(v) for v in pair_vals[i:i+4]]
            if idx == list(range(idx[0], idx[0] + 4)):
                return penalty + 30
        # Kiểm tra 3 đôi thông
        for i in range(len(pair_vals) - 2):
            idx = [rules.VALUES.index(v) for v in pair_vals[i:i+3]]
            if idx == list(range(idx[0], idx[0] + 3)):
                return penalty + 20
    return penalty