import pygame
from common import deck
from tienlen import rules
from tienlen import ai
from common import settings
from common import save

class GameState:
    def __init__(self, font, small_font):
        self.font = font
        self.small_font = small_font
        self.player_name = save.load_current_player_name()
        self.winner_of_last_game = None
        self.total_scores = [save.load_player_scores(self.player_name)] + [0] * (settings.NUM_PLAYERS - 1)
        self.reset_game(is_first=True)

    def change_player_name(self, new_name):
        """Đổi tên và tải lại điểm số tương ứng với tên đó."""
        self.player_name = new_name
        save.save_current_player_name(new_name)
        self.player_name = save.load_current_player_name() # Ensure player_name is loaded from file after saving
        self.total_scores = [save.load_player_scores(self.player_name)] + [0] * (settings.NUM_PLAYERS - 1)

    def reset_game(self, is_first=True):
        self.full_deck = deck.create_deck()
        deck.shuffle_deck(self.full_deck)
        raw_hands = deck.deal_hands(self.full_deck)
        self.player_hands = [rules.sort_cards(hand) for hand in raw_hands[:settings.NUM_PLAYERS]]

        self.is_first_game = is_first
        self.game_over = False
        self.is_first_move = True
        self.passed_players = [False] * settings.NUM_PLAYERS

        # Nếu không phải ván đầu và đã có người thắng trước đó, người đó được đi trước
        if not is_first and self.winner_of_last_game is not None:
            self.current_turn = self.winner_of_last_game
        else:
            self.current_turn = 0
            if is_first:
                self.winner_of_last_game = None

        self.selected_cards = []
        self.played_cards = []
        self.last_player_index = -1
        
        # Cập nhật lại mảng điểm số nếu số người chơi thay đổi
        if len(self.total_scores) != settings.NUM_PLAYERS:
            self.total_scores = [save.load_player_scores(self.player_name)] + [0] * (settings.NUM_PLAYERS - 1)
        self.game_message = "Đến lượt của bạn!" if self.current_turn == 0 else f"Đến lượt của Bot {self.current_turn}!"
        
        self.special_combo_message = None
        self.special_combo_timer = 0
        self.bot_timer = pygame.time.get_ticks()
        self.turn_start_time = pygame.time.get_ticks()

        # Kiểm tra tới trắng ngay sau khi chia bài
        for i, hand in enumerate(self.player_hands):
            win_type = rules.check_instant_win(hand, self.is_first_game)
            if win_type:
                self.special_combo_message = win_type
                self.special_combo_timer = pygame.time.get_ticks()
                self.game_message = f"Người chơi {i} thắng trắng!"
                self.update_final_scores(i) # Ghi nhận người thắng để ván sau đi trước

    def next_turn(self):
        self.is_first_move = False
        
        # Tìm người chơi tiếp theo chưa bỏ lượt
        count = 0
        while count < settings.NUM_PLAYERS:
            self.current_turn = (self.current_turn - 1) % settings.NUM_PLAYERS
            if not self.passed_players[self.current_turn] and len(self.player_hands[self.current_turn]) > 0:
                break
            count += 1

        # Nếu chỉ còn 1 người duy nhất chưa bỏ lượt, kết thúc vòng (Round)
        active_players = [i for i, p in enumerate(self.passed_players) if not p and len(self.player_hands[i]) > 0]
        if len(active_players) <= 1:
            if len(active_players) == 1:
                self.current_turn = active_players[0]
            self.played_cards = []
            self.passed_players = [False] * settings.NUM_PLAYERS
            self.last_player_index = -1

        # Reset timer mỗi khi chuyển lượt
        self.bot_timer = pygame.time.get_ticks()
        self.turn_start_time = pygame.time.get_ticks()

    def handle_first_move_logic(self):
        """Xác định ai có 3 bích để đi trước nếu là ván đầu"""
        if self.is_first_move and self.is_first_game:
            for i, hand in enumerate(self.player_hands):
                if any(c.id == "3♠" for c in hand):
                    if self.current_turn != i:
                        self.current_turn = i
                        self.bot_timer = pygame.time.get_ticks()
                        self.turn_start_time = pygame.time.get_ticks()
                        self.game_message = "Bạn có 3 bích, hãy đánh trước!" if i == 0 else f"Bot {i} có 3 bích, hãy đánh trước!"

    def bot_play(self, start_anim_callback):
        hand = self.player_hands[self.current_turn]
        # Bot chỉ bị bắt buộc đánh 3 bích nếu là ván đầu tiên của phiên chơi
        best_move = ai.get_bot_move(hand, self.played_cards, self.last_player_index, self.current_turn, self.is_first_move and self.is_first_game)

        if best_move:
            # Gọi hiệu ứng bay bài trước khi xóa bài khỏi tay Bot
            start_anim_callback(best_move, self.current_turn)
            for c in best_move:
                hand.remove(c)
            self.game_message = f"Bot {self.current_turn} vừa đánh {', '.join(str(c) for c in best_move)}"
        else:
            self.passed_players[self.current_turn] = True
            self.game_message = f"Bot {self.current_turn} bỏ lượt"
            self.next_turn()

    def update_final_scores(self, winner_idx):
        """Tính toán và cập nhật điểm số cuối ván."""
        total_penalty_pool = 0
        for i, hand in enumerate(self.player_hands):
            if i != winner_idx:
                penalty = save.calculate_penalty(hand)
                self.total_scores[i] -= penalty
                total_penalty_pool += penalty
        
        # Người thắng nhận được tổng điểm phạt của những người còn lại
        self.total_scores[winner_idx] += total_penalty_pool
        save.save_player_scores(self.player_name, self.total_scores[0]) # Chỉ lưu điểm cá nhân của người chơi
        self.winner_of_last_game = winner_idx
        self.game_over = True
