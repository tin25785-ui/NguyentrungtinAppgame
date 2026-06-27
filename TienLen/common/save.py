import json
import os
from tienlen import rules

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
    Tính toán tổng điểm phạt dựa trên bài còn trên tay chuẩn ZingPlay:
    1 lá rác = 1 điểm. Cóng (13 lá) = phạt 26 điểm.
    Heo đen = 1, Heo đỏ = 2.
    3 đôi thông = 3, Tứ quý = 4, 4 đôi thông = 5.
    """
    if len(hand) == 13:
        penalty = 26 # Bị Cóng (chết ngợp)
    else:
        penalty = len(hand) # Mỗi lá rác là 1 điểm
        
    values = [rules.get_card_value_only(c) for c in hand]
    value_counts = {v: values.count(v) for v in set(values)}

    # Phạt Heo
    for card in hand:
        if card.value == '2':
            if card.suit in ['♠', '♣']: penalty += 1  # Heo đen
            else: penalty += 2 # Heo đỏ
    
    # Phạt Tứ quý
    for v in value_counts:
        if value_counts[v] == 4:
            penalty += 4 # Tứ quý
            
    # Kiểm tra Đôi thông
    unique_vals = sorted(value_counts.keys(), key=lambda v: rules.VALUES.index(v))
    pair_vals = [v for v in unique_vals if value_counts[v] >= 2 and v != '2']
    
    has_4_doi_thong = False
    
    if len(pair_vals) >= 4:
        for i in range(len(pair_vals) - 3):
            idx = [rules.VALUES.index(v) for v in pair_vals[i:i+4]]
            if idx == list(range(idx[0], idx[0] + 4)):
                penalty += 5 # 4 đôi thông
                has_4_doi_thong = True
                break
                
    if not has_4_doi_thong and len(pair_vals) >= 3:
        for i in range(len(pair_vals) - 2):
            idx = [rules.VALUES.index(v) for v in pair_vals[i:i+3]]
            if idx == list(range(idx[0], idx[0] + 3)):
                penalty += 3 # 3 đôi thông
                break

    return penalty
