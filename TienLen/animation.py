import pygame

class CardAnimation:
    def __init__(self, duration=500):
        self.duration = duration
        self.cards = []
        self.start_pos = (0, 0)
        self.end_pos = (0, 0)
        self.start_time = 0
        self.player_idx = -1
        self.active = False

    def start(self, cards, player_idx, start_pos, end_pos):
        """Bắt đầu hiệu ứng bay bài."""
        self.cards = list(cards)
        self.player_idx = player_idx
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.start_time = pygame.time.get_ticks()
        self.active = True

    def update(self):
        """Cập nhật trạng thái hoạt ảnh. Trả về kết quả khi kết thúc."""
        if not self.active:
            return None

        elapsed = pygame.time.get_ticks() - self.start_time
        if elapsed >= self.duration:
            result = {
                'cards': self.cards,
                'player_idx': self.player_idx
            }
            self.active = False
            return result
        return None

    def get_progress(self):
        """Trả về tiến độ hoạt ảnh từ 0.0 đến 1.0."""
        if not self.active:
            return 1.0
        elapsed = pygame.time.get_ticks() - self.start_time
        return min(1.0, elapsed / self.duration)

    def get_current_pos(self):
        """Tính toán vị trí hiện tại dựa trên thời gian (Lerp)."""
        if not self.active:
            return self.end_pos
        
        elapsed = pygame.time.get_ticks() - self.start_time
        t = min(1.0, elapsed / self.duration)
        curr_x = self.start_pos[0] + (self.end_pos[0] - self.start_pos[0]) * t
        curr_y = self.start_pos[1] + (self.end_pos[1] - self.start_pos[1]) * t
        return (curr_x, curr_y)

class DealAnimation:
    def __init__(self, card_duration=400, interval=40):
        self.card_duration = card_duration # Thời gian 1 lá bài bay
        self.interval = interval           # Khoảng cách thời gian giữa mỗi lá bài
        self.active = False
        self.start_time = 0
        self.deck_pos = (0, 0)
        self.targets = [] # Danh sách vị trí đích của 52 lá

    def start(self, deck_pos, player_positions):
        """Bắt đầu hiệu ứng chia bài: deck_pos là trung tâm, player_positions là 4 góc."""
        self.deck_pos = deck_pos
        self.targets = []
        # Xen kẽ chia cho từng người: P0, P1, P2, P3 rồi lặp lại
        for i in range(13):
            for p_pos in player_positions:
                self.targets.append(p_pos)
        self.start_time = pygame.time.get_ticks()
        self.active = True

    def update(self):
        if not self.active: return
        now = pygame.time.get_ticks()
        total_time = (len(self.targets) - 1) * self.interval + self.card_duration
        if now - self.start_time > total_time:
            self.active = False

    def draw(self, screen, card_img):
        now = pygame.time.get_ticks()
        for i, target in enumerate(self.targets):
            card_start = self.start_time + i * self.interval
            if now < card_start: continue
            
            elapsed = now - card_start
            t = min(1.0, elapsed / self.card_duration)
            
            curr_x = self.deck_pos[0] + (target[0] - self.deck_pos[0]) * t
            curr_y = self.deck_pos[1] + (target[1] - self.deck_pos[1]) * t
            screen.blit(card_img, (curr_x, curr_y))