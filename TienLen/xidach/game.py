import pygame
import time
from common import deck
from xidach import rules
from common import settings
from common import save

# Game Phases
PHASE_DEAL = 0
PHASE_PLAYER_TURNS = 1
PHASE_DEALER_TURN = 2
PHASE_REVEAL = 3
PHASE_GAME_OVER = 4

class GameState:
    def __init__(self, font, small_font):
        self.font = font
        self.small_font = small_font
        self.player_name = save.load_current_player_name()
        
        # Tiền vàng (Chip)
        n = settings.NUM_PLAYERS
        self.gold = [save.load_player_scores(self.player_name)] + [10000] * (n - 1)
        
        self.reset_game()

    def reset_game(self):
        self.deck = deck.create_deck()
        deck.random.shuffle(self.deck)
        
        n = settings.NUM_PLAYERS
        while len(self.gold) < n:
            self.gold.append(10000)
            
        self.hands = [[] for _ in range(n)]
        self.animating_cards = [] # Các lá bài đang bay
        self.statuses = ['playing'] * n 
        self.current_turn = 0
        self.phase = PHASE_DEAL
        
        self.deal_timer = 0
        self.cards_dealt = 0
        
        self.bet_amount = 1000 # Mức cược mặc định
        self.messages = [] # Lưu các thông báo bay lên (Win/Lose)
        
        # Thông tin Xì bàng / Xì dách để lật sớm
        self.instant_wins = []

    def start_deal(self):
        self.phase = PHASE_DEAL
        self.deal_timer = pygame.time.get_ticks()
        self.cards_dealt = 0
        self.deck = deck.shuffle_deck(deck.create_deck())
        
        n = settings.NUM_PLAYERS
        while len(self.gold) < n:
            self.gold.append(10000)
            
        self.hands = [[] for _ in range(n)]
        self.animating_cards = []
        self.statuses = ['playing'] * n 
        self.checked_players = [False] * (n - 1) # Trạng thái bị xét bài
        self.instant_wins = []
        self.messages = []

    def update_deal(self):
        """Hàm cập nhật logic chia bài (mỗi người 2 lá)"""
        if self.phase != PHASE_DEAL: return
        
        now = pygame.time.get_ticks()
        n = settings.NUM_PLAYERS
        if now - self.deal_timer > 500: # Khoảng cách giữa các lá bài bay
            if self.cards_dealt < n * 2:
                player_idx = self.cards_dealt % n
                card = self.deck.pop()
                self.animating_cards.append({
                    'card': card,
                    'player': player_idx,
                    'start_time': now,
                    'duration': 400
                })
                self.cards_dealt += 1
                self.deal_timer = now
                return True # Báo hiệu phát âm thanh
            else:
                if not self.animating_cards: # Chờ bài bay xong
                    self.check_instant_wins()
                    if self.phase == PHASE_DEAL:
                        self.phase = PHASE_PLAYER_TURNS
                        self.current_turn = 0
        return False

    def check_instant_wins(self):
        """Kiểm tra Xì bàng, Xì dách đầu game"""
        n = settings.NUM_PLAYERS
        dealer_idx = n - 1
        
        # Determine if the dealer has Blackjack
        dealer_type, dealer_score = rules.get_hand_type(self.hands[dealer_idx])
        dealer_blackjack = dealer_type in [rules.XI_BANG, rules.XI_DACH]
        
        for i in range(n):
            h_type, _ = rules.get_hand_type(self.hands[i])
            if h_type in [rules.XI_BANG, rules.XI_DACH]:
                self.statuses[i] = 'blackjack'
                self.instant_wins.append(i)
                self.add_message(i, rules.get_hand_name(h_type, 21), (255, 215, 0))
                
        if dealer_blackjack:
            self.check_all_remaining()

    def update_animations(self):
        """Cập nhật các lá bài đang bay, nếu bay xong thì đưa vào tay"""
        now = pygame.time.get_ticks()
        for anim in self.animating_cards[:]:
            if now - anim['start_time'] >= anim['duration']:
                self.hands[anim['player']].append(anim['card'])
                self.animating_cards.remove(anim)
                
                # Check status nếu đang rút bài (không phải lúc chia bài đầu game)
                if self.phase in [PHASE_PLAYER_TURNS, PHASE_DEALER_TURN]:
                    h_type, h_score = rules.get_hand_type(self.hands[anim['player']])
                    if h_type == rules.QUAC:
                        self.statuses[anim['player']] = 'busted'
                        if anim['player'] == 0: self.add_message(0, "Quắc!", (231, 76, 60))
                    elif h_type == rules.NGU_LINH:
                        self.statuses[anim['player']] = 'stand'
                        if anim['player'] == 0: self.add_message(0, "Ngũ Linh!", (46, 204, 113))

    def hit(self, player_idx):
        """Rút 1 lá bài (Bắt đầu bay)"""
        if len(self.hands[player_idx]) < 5 and self.statuses[player_idx] == 'playing':
            card = self.deck.pop()
            self.animating_cards.append({
                'card': card,
                'player': player_idx,
                'start_time': pygame.time.get_ticks(),
                'duration': 400
            })

    def stand(self, player_idx):
        """Dằng bài"""
        self.statuses[player_idx] = 'stand'

    def next_turn(self):
        self.current_turn += 1
        n = settings.NUM_PLAYERS
        
        # Bỏ qua những người đã có Xì bàng/Xì dách hoặc đã Quắc
        while self.current_turn < n - 1 and self.statuses[self.current_turn] != 'playing':
            self.current_turn += 1
            
        if self.current_turn >= n - 1:
            self.phase = PHASE_DEALER_TURN
            self.current_turn = n - 1 # Turn của nhà cái

    def run_bot_turn(self, bot_idx):
        """Logic AI đơn giản cho Bot con"""
        h_type, score = rules.get_hand_type(self.hands[bot_idx])
        if h_type in [rules.QUAC, rules.NGU_LINH] or self.statuses[bot_idx] != 'playing':
            self.stand(bot_idx)
            return True # Đã xong
            
        if score < 16:
            self.hit(bot_idx)
            return False # Đang rút thêm
        else:
            # 16-21 điểm: Xác suất rút tiếp giảm dần
            import random
            if score == 16 and random.random() < 0.6: self.hit(bot_idx)
            elif score == 17 and random.random() < 0.3: self.hit(bot_idx)
            elif score == 18 and random.random() < 0.1: self.hit(bot_idx)
            else: self.stand(bot_idx)
            return True

    def run_dealer_turn(self):
        """Logic của Dealer (Nhà cái)"""
        import random
        n = settings.NUM_PLAYERS
        dealer_idx = n - 1
        h_type, score = rules.get_hand_type(self.hands[dealer_idx])
        
        # Nếu đã Quắc hoặc Ngũ Linh, Xì Bàng, Xì Dách -> Xét tất cả những người chưa xét
        if h_type in [rules.XI_BANG, rules.XI_DACH, rules.NGU_LINH, rules.QUAC]:
            self.check_all_remaining()
            return True
            
        # Kiểm tra xem còn ai chưa xét không
        unchecked = [i for i in range(n - 1) if not self.checked_players[i] and i not in self.instant_wins]
        if not unchecked:
            self.phase = PHASE_GAME_OVER
            return True
            
        # Nếu điểm <= 16 -> Bắt buộc phải rút
        if score <= 16:
            self.hit(dealer_idx)
            return False
            
        # Nếu điểm >= 17 và < 21
        # Quyết định: 1. Xét 1 người ngẫu nhiên, hoặc 2. Rút thêm bài (nếu điểm 17, 18, 19)
        # Để kịch tính, nếu điểm < 19, nhà cái có 30% tỷ lệ liều lĩnh rút thêm trước khi xét tiếp!
        if score < 19 and random.random() < 0.3:
            self.hit(dealer_idx)
            return False
            
        # Quyết định Xét bài 1 người ngẫu nhiên
        target = random.choice(unchecked)
        self.check_player(target, score, h_type)
        return False
        
    def check_player(self, i, d_score, d_type):
        """Nhà cái xét bài 1 người chơi cụ thể"""
        n = settings.NUM_PLAYERS
        dealer_idx = n - 1
        self.checked_players[i] = True
        result = rules.compare_hands(self.hands[i], self.hands[dealer_idx])
        if result == 1:
            self.gold[i] += self.bet_amount
            self.gold[dealer_idx] -= self.bet_amount
            self.add_message(i, f"+{self.bet_amount}", (46, 204, 113))
        elif result == -1:
            self.gold[i] -= self.bet_amount
            self.gold[dealer_idx] += self.bet_amount
            self.add_message(i, f"-{self.bet_amount}", (231, 76, 60))
        else:
            self.add_message(i, "Hòa", (200, 200, 200))
            
    def check_all_remaining(self):
        """Xét tất cả những người còn lại (khi nhà cái Quắc hoặc quyết định ngửa bài)"""
        n = settings.NUM_PLAYERS
        dealer_idx = n - 1
        h_type, score = rules.get_hand_type(self.hands[dealer_idx])
        for i in range(n - 1):
            if not self.checked_players[i] and i not in self.instant_wins:
                self.check_player(i, score, h_type)
        self.phase = PHASE_GAME_OVER

    def settle_bets(self):
        # Hàm này không còn dùng nữa vì đã chuyển sang check_player từng người
        pass
        save.save_player_scores(self.player_name, self.gold[0])

    def add_message(self, player_idx, text, color):
        self.messages.append({"player": player_idx, "text": text, "color": color, "time": pygame.time.get_ticks()})
