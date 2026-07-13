import pygame
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import settings, ui, deck, save, animation
from xidach import game, rules

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = settings.WIDTH, settings.HEIGHT
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Xì Dách")

VIETNAMESE_FONTS = "segoeui,arial,tahoma,verdana"
font = pygame.font.SysFont(VIETNAMESE_FONTS, 24, bold=True)
large_font = pygame.font.SysFont(VIETNAMESE_FONTS, 36, bold=True)
small_font = pygame.font.SysFont(VIETNAMESE_FONTS, 20, bold=True)
title_font = pygame.font.SysFont(VIETNAMESE_FONTS, 56, bold=True)

# Load Assets
try:
    bg_img = pygame.image.load("assets/game_table_bg.png").convert()
    bg_img = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
except:
    bg_img = pygame.Surface((WIDTH, HEIGHT))
    bg_img.fill((30, 30, 30))

try:
    start_background = pygame.image.load("assets/lobby_bg.png").convert()
    start_background = pygame.transform.smoothscale(start_background, (WIDTH, HEIGHT))
except:
    start_background = bg_img

game_logo = None

# Tải Avatar
avatars = {}
try:
    av_p = pygame.image.load("assets/avatar_player.png").convert_alpha()
    av_b = pygame.image.load("assets/avatar_bot.png").convert_alpha()
    avatars[0] = pygame.transform.smoothscale(av_p, (100, 100))
    for i in range(1, 10):
        avatars[i] = pygame.transform.smoothscale(av_b, (100, 100))
except:
    pass

try:
    deal_sound = pygame.mixer.Sound("assets/sounds/deal.wav")
except:
    deal_sound = None

import math
import array

try:
    # Tự động tạo một âm thanh "pop" cực kỳ nhẹ nhàng (tần số 300Hz, dài 0.05s) bằng sóng Sine
    sample_rate = pygame.mixer.get_init()[0]
    duration = 0.05
    num_samples = int(sample_rate * duration)
    
    # Tạo mảng âm thanh stereo (2 kênh)
    buf = array.array('h')
    for i in range(num_samples):
        t = i / sample_rate
        envelope = math.exp(-t * 80)
        val = int(math.sin(2 * math.pi * 300 * t) * envelope * 32767 * 0.1)
        buf.append(val) # Kênh trái
        buf.append(val) # Kênh phải
        
    play_sound = pygame.sndarray.make_sound(buf)
    play_sound.set_volume(0.3)
except Exception as e:
    print("Cannot generate sound:", e)
    try:
        play_sound = pygame.mixer.Sound("assets/sounds/play.wav")
        play_sound.set_volume(0.1)
    except:
        play_sound = None

try:
    win_sound = pygame.mixer.Sound("assets/sounds/win.wav")
    lose_sound = pygame.mixer.Sound("assets/sounds/lose.wav")
    
    # Chỉnh âm lượng nhẹ nhàng giống Tiến Lên
    if win_sound: win_sound.set_volume(0.3)
    if lose_sound: lose_sound.set_volume(0.3)
except: 
    win_sound = lose_sound = None

# Vị trí người chơi (Center X, Center Y của vùng chứa)
def get_positions(num_players):
    pos = {}
    pos[0] = (WIDTH // 2, HEIGHT - 150)
    pos[num_players - 1] = (WIDTH // 2, 120) # Dealer
    
    if num_players == 8:
        pos[1] = (150, HEIGHT - 200) # Bottom Left
        pos[2] = (150, HEIGHT // 2 - 50) # Middle Left
        pos[3] = (300, 200) # Top Left
        pos[4] = (WIDTH - 300, 200) # Top Right
        pos[5] = (WIDTH - 150, HEIGHT // 2 - 50) # Middle Right
        pos[6] = (WIDTH - 150, HEIGHT - 200) # Bottom Right
    elif num_players == 4:
        pos[1] = (150, HEIGHT // 2)
        pos[2] = (WIDTH - 150, HEIGHT // 2)
    elif num_players == 2:
        pass
    return pos

game_state = game.GameState(font, small_font)

btn_hit = ui.Button(50, HEIGHT - 100, 180, 60, "BỐC BÀI", (243, 156, 18), font) # Màu vàng cam
btn_stand = ui.Button(WIDTH - 230, HEIGHT - 100, 180, 60, "DẰNG BÀI", (39, 174, 96), font) # Màu xanh lá
btn_next = ui.Button(WIDTH//2 - 100, HEIGHT // 2 + 70, 200, 50, "VÁN MỚI", (255, 215, 0), font)
btn_exit = ui.Button(WIDTH - 120, 20, 100, 40, "THOÁT", (231, 76, 60), small_font)

RIGHT_CENTER_X = 900
btn_start = ui.Button(RIGHT_CENTER_X - 100, 560, 200, 60, "BẮT ĐẦU", (231, 76, 60), font)

# --- Lobby variables ---
input_name = save.load_current_player_name()
composition = "" 
input_active = False
cursor_visible = True
cursor_blink_timer = pygame.time.get_ticks()
pygame.key.start_text_input()
input_rect = pygame.Rect(0, 0, 0, 0)

sound_enabled = True
sound_button = ui.Button(20, HEIGHT - 70, 50, 50, "🔊", (50, 50, 50), font)

mode_8_button = ui.Button(0, 0, 110, 40, "8 NGƯỜI", settings.GREEN, small_font)
mode_4_button = ui.Button(0, 0, 110, 40, "4 NGƯỜI", settings.GREEN, small_font)
mode_2_button = ui.Button(0, 0, 110, 40, "2 NGƯỜI", settings.GRAY, small_font)
bot_diff_button = ui.Button(0, 0, 350, 40, "BOT: DỄ", settings.GRAY, small_font)

particle_system = animation.ParticleSystem()

clock = pygame.time.Clock()
running = True
is_playing = False

# Timer cho Bot
bot_timer = 0
BOT_DELAY = 2000 # 2 giây suy nghĩ cho giống người

def draw_card(surface, card, x, y, darkened=False):
    """Vẽ một lá bài ngửa"""
    rect = pygame.Rect(x, y, settings.CARD_SIZE[0], settings.CARD_SIZE[1])
    pygame.draw.rect(surface, settings.WHITE, rect, border_radius=5)
    pygame.draw.rect(surface, settings.BLACK, rect, 1, border_radius=5)
    
    color = settings.RED if card.is_red() else settings.BLACK
    val_surf = small_font.render(card.value, True, color)
    surface.blit(val_surf, (x + 5, y + 2))
    
    suit_surf = large_font.render(card.suit, True, color)
    suit_rect = suit_surf.get_rect(center=(x + settings.CARD_SIZE[0]//2, y + settings.CARD_SIZE[1]//2))
    surface.blit(suit_surf, suit_rect)
    
    if darkened:
        overlay = pygame.Surface((settings.CARD_SIZE[0], settings.CARD_SIZE[1]), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (x, y))

def draw_card_back(surface, x, y, darkened=False):
    """Vẽ một lá bài úp"""
    rect = pygame.Rect(x, y, settings.CARD_SIZE[0], settings.CARD_SIZE[1])
    pygame.draw.rect(surface, settings.BOT_CARD_BACK_COLOR, rect, border_radius=5)
    pygame.draw.rect(surface, settings.WHITE, rect, 1, border_radius=5)
    
    if darkened:
        overlay = pygame.Surface((settings.CARD_SIZE[0], settings.CARD_SIZE[1]), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (x, y))
    
def draw_player_box(idx, x, y):
    box_w = 180
    box_h = 60
    box_color = (100, 0, 100) # Tím sòng bài
    
    n = settings.NUM_PLAYERS
    
    # Tính tọa độ box
    if idx == n - 1: # Dealer
        box_x, box_y = x - box_w // 2, y - 70
        is_right_side = False
    elif idx == 0: # Player
        box_x, box_y = x - box_w // 2, y + 80
        is_right_side = False
    else: 
        if x < WIDTH // 2: # Avatar bên trái
            box_x, box_y = x - 30, y - 50
            is_right_side = False
        else: # Avatar bên phải
            box_x, box_y = x - box_w + 30, y - 50
            is_right_side = True
        
    # Vẽ nền
    pygame.draw.rect(screen, box_color, (box_x, box_y, box_w, box_h), border_radius=10)
    pygame.draw.rect(screen, (255, 215, 0) if game_state.current_turn == idx else (200, 200, 200), (box_x, box_y, box_w, box_h), 2, border_radius=10)
    
    name = game_state.player_name if idx == 0 else f"Nhà Cái" if idx == n - 1 else f"Bot {idx}"
    gold_str = f"${game_state.gold[idx]}"
    
    # Vẽ Avatar và Text
    av = avatars.get(idx)
    av_scaled = pygame.transform.scale(av, (50, 50)) if av else None
    
    if is_right_side: # Chữ trái, ảnh phải
        if av_scaled:
            av_rect = av_scaled.get_rect(center=(box_x + box_w - 30, box_y + 30))
            screen.blit(av_scaled, av_rect)
        ui.draw_text(screen, name, small_font, settings.WHITE, (box_x + 10, box_y + 10))
        ui.draw_text(screen, gold_str, small_font, (255, 215, 0), (box_x + 10, box_y + 30))
    else:
        if av_scaled:
            av_rect = av_scaled.get_rect(center=(box_x + 30, box_y + 30))
            screen.blit(av_scaled, av_rect)
        ui.draw_text(screen, name, small_font, settings.WHITE, (box_x + 65, box_y + 10))
        ui.draw_text(screen, gold_str, small_font, (255, 215, 0), (box_x + 65, box_y + 30))

def draw_player(idx):
    positions = get_positions(settings.NUM_PLAYERS)
    if idx not in positions: return
    x, y = positions[idx]
    
    # Vẽ Box
    draw_player_box(idx, x, y)
    
    # Vẽ Bài
    hand = game_state.hands[idx]
    if not hand: return
    
    # Tính vị trí vẽ bài sao cho ra giữa
    card_w = settings.CARD_SIZE[0]
    spacing = 15 # Thu hẹp khoảng cách cho bài khít nhau
    total_w = card_w + (len(hand) - 1) * spacing
    
    n = settings.NUM_PLAYERS
    
    if idx == 0:
        start_x = x - total_w // 2
        start_y = y - 50
    elif idx == n - 1:
        start_x = x - total_w // 2
        start_y = y + 10
    else:
        if x < WIDTH // 2: # Left side
            start_x = x + 160
            start_y = y - 50
        else: # Right side
            start_x = x - 160 - total_w
            start_y = y - 50
        
    # Quyết định lật bài hay úp bài
    is_revealed = (idx == 0) or (game_state.phase in [game.PHASE_REVEAL, game.PHASE_GAME_OVER]) or (idx in game_state.instant_wins)
    if idx < n - 1:
        is_revealed = is_revealed or game_state.checked_players[idx]
    elif idx == n - 1:
        is_revealed = is_revealed or any(game_state.checked_players)
        
    is_darkened = False
    if game_state.statuses[idx] != 'playing':
        if idx == n - 1:
            if game_state.phase not in [game.PHASE_GAME_OVER, game.PHASE_REVEAL]:
                is_darkened = True
        else:
            if not game_state.checked_players[idx] and game_state.phase not in [game.PHASE_GAME_OVER, game.PHASE_REVEAL]:
                is_darkened = True
    
    for i, card in enumerate(hand):
        cx, cy = start_x + i * spacing, start_y
        if is_revealed:
            draw_card(screen, card, cx, cy, is_darkened)
        else:
            draw_card_back(screen, cx, cy, is_darkened)
            
    # Vẽ Badge Điểm (Nếu bài ngửa)
    if is_revealed:
        h_type, score = rules.get_hand_type(hand)
        # Chỉ hiện text Quắc, Ngũ Linh, Xì Dách, Xì Bàng, hoặc số điểm
        badge_text = rules.get_hand_name(h_type, score)
        
        badge_color = (231, 76, 60) if h_type == rules.QUAC else (241, 196, 15) # Đỏ hoặc Vàng
        text_color = settings.WHITE if h_type == rules.QUAC else settings.BLACK
        
        # Vị trí huy hiệu: Nằm ngay cạnh lá bài cuối
        last_card_x = start_x + (len(hand) - 1) * spacing
        badge_x, badge_y = last_card_x + card_w + 5, start_y + 15
        
        surf = small_font.render(badge_text, True, text_color)
        bg_rect = surf.get_rect(midleft=(badge_x, badge_y))
        bg_rect.inflate_ip(10, 10) # Tạo padding
        pygame.draw.rect(screen, badge_color, bg_rect, border_radius=10)
        screen.blit(surf, surf.get_rect(midleft=(badge_x, badge_y)))
            
    return start_x, start_y, total_w

def draw_animating_cards():
    now = pygame.time.get_ticks()
    deck_pos = (WIDTH // 2, HEIGHT // 2 - 50)
    for anim in game_state.animating_cards:
        elapsed = now - anim['start_time']
        t = min(1.0, elapsed / anim['duration'])
        
        idx = anim['player']
        positions = get_positions(settings.NUM_PLAYERS)
        if idx not in positions: continue
        x, y = positions[idx]
        
        card_w = settings.CARD_SIZE[0]
        spacing = 15
        hand_len = len(game_state.hands[idx])
        expected_total_w = card_w + hand_len * spacing
        
        n = settings.NUM_PLAYERS
        if idx == 0:
            start_x = x - expected_total_w // 2
            start_y = y - 50
        elif idx == n - 1:
            start_x = x - expected_total_w // 2
            start_y = y + 10
        else:
            if x < WIDTH // 2: # Left side
                start_x = x + 160
                start_y = y - 50
            else:
                start_x = x - 160 - expected_total_w
                start_y = y - 50
                
        target_x = start_x + hand_len * spacing
        target_y = start_y
        
        curr_x = deck_pos[0] + (target_x - deck_pos[0]) * t
        curr_y = deck_pos[1] + (target_y - deck_pos[1]) * t
        
        is_revealed = (idx == 0) or (game_state.phase in [game.PHASE_REVEAL, game.PHASE_GAME_OVER]) or (idx in game_state.instant_wins)
        if idx < n - 1:
            is_revealed = is_revealed or game_state.checked_players[idx]
        elif idx == n - 1:
            is_revealed = is_revealed or any(game_state.checked_players)
            
        if is_revealed:
            draw_card(screen, anim['card'], curr_x, curr_y)
        else:
            draw_card_back(screen, curr_x, curr_y)

def draw_messages():
    now = pygame.time.get_ticks()
    positions = get_positions(settings.NUM_PLAYERS)
    for msg in game_state.messages[:]:
        if now - msg["time"] > 3000: # Xóa sau 3 giây
            game_state.messages.remove(msg)
            continue
        if msg["player"] not in positions: continue
        x, y = positions[msg["player"]]
        # Tính toán Y bay lên
        offset = (now - msg["time"]) / 3000 * 50
        ui.draw_text(screen, msg["text"], large_font, msg["color"], (x, y - 80 - offset), center=True)

prev_phase = game_state.phase

while running:
    mouse_pos = pygame.mouse.get_pos()
    
    # Update buttons based on state
    if not is_playing:
        btn_start.update(mouse_pos)
        btn_exit.update(mouse_pos)
    else:
        btn_exit.update(mouse_pos)
        if game_state.phase == game.PHASE_PLAYER_TURNS and game_state.current_turn == 0:
            btn_hit.update(mouse_pos)
            btn_stand.update(mouse_pos)
        if game_state.phase == game.PHASE_GAME_OVER:
            btn_next.update(mouse_pos)
    
    # Kích hoạt âm thanh thắng thua
    if prev_phase != game.PHASE_GAME_OVER and game_state.phase == game.PHASE_GAME_OVER:
        # Kiểm tra xem người chơi thắng hay thua
        dealer_idx = settings.NUM_PLAYERS - 1
        if rules.compare_hands(game_state.hands[0], game_state.hands[dealer_idx]) == 1:
            if win_sound: win_sound.play()
        else:
            if lose_sound: lose_sound.play()
            
    prev_phase = game_state.phase
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if not is_playing:
            if event.type == pygame.TEXTEDITING:
                if input_active:
                    composition = event.text
            elif event.type == pygame.TEXTINPUT:
                if input_active:
                    composition = ""
                    if len(input_name) < 12:
                        input_name += event.text
                        save.save_current_player_name(input_name)
            elif event.type == pygame.KEYDOWN:
                if input_active:
                    if event.key == pygame.K_BACKSPACE:
                        if composition:
                            composition = composition[:-1]
                        elif len(input_name) > 0:
                            input_name = input_name[:-1]
                            save.save_current_player_name(input_name)
                            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not is_playing:
                if sound_button.handle_click(event.pos):
                    sound_enabled = not sound_enabled
                    sound_button.text = "🔊" if sound_enabled else "🔇"
                    vol = 0.3 if sound_enabled else 0
                    if win_sound: win_sound.set_volume(vol)
                    if lose_sound: lose_sound.set_volume(vol)
                    if play_sound: play_sound.set_volume(vol)
                
                if mode_8_button.handle_click(event.pos):
                    settings.NUM_PLAYERS = 8
                    game_state.reset_game()
                if mode_4_button.handle_click(event.pos):
                    settings.NUM_PLAYERS = 4
                    game_state.reset_game()
                if mode_2_button.handle_click(event.pos):
                    settings.NUM_PLAYERS = 2
                    game_state.reset_game()
                if bot_diff_button.handle_click(event.pos):
                    settings.BOT_DIFFICULTY = "HARD" if settings.BOT_DIFFICULTY == "EASY" else "EASY"
                    
                if input_rect.collidepoint(event.pos):
                    input_active = True
                else:
                    input_active = False
                    
                if btn_start.handle_click(event.pos):
                    is_playing = True
                    game_state.player_name = input_name.strip() or "TIN"
                    game_state.gold[0] = save.load_all_player_scores().get(game_state.player_name.upper(), 50000)
                    game_state.start_deal()
                elif btn_exit.handle_click(event.pos):
                    running = False
            else:
                if btn_exit.handle_click(event.pos):
                    running = False
                    
                if game_state.phase == game.PHASE_PLAYER_TURNS and game_state.current_turn == 0:
                    if btn_hit.handle_click(event.pos):
                        game_state.hit(0)
                        if play_sound: play_sound.play()
                        if game_state.statuses[0] != 'playing':
                            game_state.next_turn()
                            bot_timer = pygame.time.get_ticks()
                    elif btn_stand.handle_click(event.pos):
                        game_state.stand(0)
                        if play_sound: play_sound.play()
                        game_state.next_turn()
                        bot_timer = pygame.time.get_ticks()
                        
                if game_state.phase == game.PHASE_GAME_OVER:
                    if btn_next.handle_click(event.pos):
                        if play_sound: play_sound.play()
                        game_state.start_deal()

    # Xử lý Logic Game
    game_state.update_animations()
    
    if game_state.phase == game.PHASE_DEAL:
        if game_state.update_deal():
            if play_sound: play_sound.play() # Dùng âm thanh nhẹ nhàng thay cho deal_sound
    
    elif game_state.phase == game.PHASE_PLAYER_TURNS:
        if game_state.current_turn > 0 and game_state.current_turn < settings.NUM_PLAYERS - 1 and not game_state.animating_cards:
            now = pygame.time.get_ticks()
            if now - bot_timer > BOT_DELAY:
                done = game_state.run_bot_turn(game_state.current_turn)
                bot_timer = now
                if play_sound and not done: play_sound.play()
                if done:
                    game_state.next_turn()

    elif game_state.phase == game.PHASE_DEALER_TURN and not game_state.animating_cards:
        now = pygame.time.get_ticks()
        if now - bot_timer > BOT_DELAY:
            done = game_state.run_dealer_turn()
            bot_timer = now
            if play_sound and not done: play_sound.play()

    # RENDER
    if not is_playing:
        screen.blit(start_background, (0, 0))
        
        # Vẽ lớp phủ tối (Dark overlay)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        # Tiêu đề
        title = "XÌ DÁCH CASINO"
        ui.draw_text(screen, title, title_font, (0, 0, 0), (RIGHT_CENTER_X + 4, 144), center=True)
        ui.draw_text(screen, title, title_font, (255, 215, 0), (RIGHT_CENTER_X, 140), center=True)
        
        # Hiệu ứng Particle (hạt bụi vàng lấp lánh) quanh tiêu đề
        import random
        if random.random() < 0.5: # 50% cơ hội sinh ra hạt mỗi frame
            px = RIGHT_CENTER_X + random.randint(-180, 180)
            py = 140 + random.randint(-20, 20)
            particle_system.emit(px, py, color=(255, 215, 0), count=1)
        
        particle_system.update()
        particle_system.draw(screen)
        
        # --- Vẽ Bảng Vàng (Leaderboard) ---
        all_player_scores_data = save.load_all_player_scores()
        current_typing_name = (input_name + composition).strip().upper() or "BẠN"
        
        full_leaderboard = sorted(all_player_scores_data.items(), key=lambda x: x[1], reverse=True)
        display_entries = full_leaderboard[:4]
        
        typing_name_in_top_4 = any(name == current_typing_name for name, _ in display_entries)
        if not typing_name_in_top_4:
            typing_score = all_player_scores_data.get(current_typing_name, 50000)
            display_entries.append((current_typing_name, typing_score))

        board_rect = pygame.Rect(80, 160, 380, 420)
        s_board = pygame.Surface((board_rect.width, board_rect.height), pygame.SRCALPHA)
        s_board.fill((0, 0, 0, 170)) 
        screen.blit(s_board, board_rect.topleft)
        pygame.draw.rect(screen, (255, 215, 0), board_rect, 2, border_radius=15)
        pygame.draw.rect(screen, settings.WHITE, board_rect.inflate(-4, -4), 1, border_radius=12)

        ui.draw_text(screen, "BẢNG VÀNG", font, (255, 215, 0), (board_rect.centerx, board_rect.y + 30), center=True)
        pygame.draw.line(screen, (150, 150, 150), (board_rect.x + 30, board_rect.y + 65), (board_rect.right - 30, board_rect.y + 65), 1)

        for i, (p_name, score) in enumerate(display_entries):
            is_current = (p_name == current_typing_name)
            p_color = (255, 215, 0) if i == 0 else (settings.GREEN if is_current else settings.WHITE)
            y_offset = board_rect.y + 85 + i * 48
            ui.draw_text(screen, f"#{i+1}", small_font, p_color, (board_rect.x + 20, y_offset))
            ui.draw_text(screen, p_name, small_font, p_color, (board_rect.x + 65, y_offset))
            score_surf = small_font.render(f"${score}", True, p_color)
            screen.blit(score_surf, (board_rect.right - score_surf.get_width() - 20, y_offset))
            if i >= 4: break

        # --- PANEL HỒ SƠ ---
        profile_rect = pygame.Rect(RIGHT_CENTER_X - 180, 430, 360, 100)
        s_profile = pygame.Surface((profile_rect.width, profile_rect.height), pygame.SRCALPHA)
        s_profile.fill((0, 0, 0, 160))
        screen.blit(s_profile, profile_rect.topleft)
        pygame.draw.rect(screen, (255, 215, 0), profile_rect, 2, border_radius=15)
        
        ui.draw_text(screen, "HỒ SƠ CỦA BẠN", small_font, (255, 215, 0), (profile_rect.centerx, profile_rect.y + 15), center=True)
        
        input_rect.centerx = profile_rect.centerx
        input_rect.y = profile_rect.y + 40
        input_rect.width = 300
        input_rect.height = 40
        
        box_color = settings.WHITE if input_active else (220, 220, 220)
        pygame.draw.rect(screen, box_color, input_rect, border_radius=8)
        pygame.draw.rect(screen, (100, 100, 100) if not input_active else settings.BLACK, input_rect, 2, border_radius=8)
        
        display_text = (input_name + composition) if (input_name + composition) else "Nhập tên..."
        text_color = settings.BLACK if (input_name + composition) else settings.GRAY
        txt_surf = font.render(display_text, True, text_color)
        
        text_x = input_rect.x + (input_rect.width - txt_surf.get_width()) // 2
        text_y = input_rect.y + (input_rect.height - txt_surf.get_height()) // 2
        screen.blit(txt_surf, (text_x, text_y))

        if input_active and cursor_visible:
            cursor_x = text_x + txt_surf.get_width() + 2
            pygame.draw.line(screen, settings.BLACK, (cursor_x, input_rect.y + 8), (cursor_x, input_rect.bottom - 8), 2)
        
        if pygame.time.get_ticks() - cursor_blink_timer > 500:
            cursor_visible = not cursor_visible
            cursor_blink_timer = pygame.time.get_ticks()

        # --- MODE & SETTINGS ---
        mode_8_button.color = settings.GREEN if settings.NUM_PLAYERS == 8 else settings.GRAY
        mode_4_button.color = settings.GREEN if settings.NUM_PLAYERS == 4 else settings.GRAY
        mode_2_button.color = settings.GREEN if settings.NUM_PLAYERS == 2 else settings.GRAY
        
        mode_8_button.rect.centerx = RIGHT_CENTER_X - 120
        mode_8_button.rect.y = 310
        mode_4_button.rect.centerx = RIGHT_CENTER_X
        mode_4_button.rect.y = 310
        mode_2_button.rect.centerx = RIGHT_CENTER_X + 120
        mode_2_button.rect.y = 310
        
        if settings.BOT_DIFFICULTY == "HARD":
            bot_diff_button.text = "BOT: KHÓ"
            bot_diff_button.color = settings.RED
        else:
            bot_diff_button.text = "BOT: DỄ"
            bot_diff_button.color = settings.GRAY
            
        bot_diff_button.rect.centerx = RIGHT_CENTER_X
        bot_diff_button.rect.y = 370
        
        mode_8_button.draw(screen)
        mode_4_button.draw(screen)
        mode_2_button.draw(screen)
        bot_diff_button.draw(screen)
        sound_button.draw(screen)
        btn_start.draw(screen)
        btn_exit.draw(screen)
        
        pygame.display.flip()
        clock.tick(settings.FPS)
        continue

    screen.blit(bg_img, (0, 0))

    # Vẽ bộ bài (Deck) ở giữa bàn nếu đang chơi
    if game_state.phase != game.PHASE_GAME_OVER:
        deck_x, deck_y = WIDTH // 2 - settings.CARD_SIZE[0]//2, HEIGHT // 2 - settings.CARD_SIZE[1]//2
        for i in range(5): # Vẽ 5 lá bài úp chồng lên nhau tạo cảm giác dày
            draw_card_back(screen, deck_x - i*2, deck_y - i*2)
            
    # Vẽ người chơi
    for i in range(settings.NUM_PLAYERS):
        draw_player(i)
        
    # Vẽ các lá bài đang bay
    draw_animating_cards()
        
    # Vẽ tin nhắn bay
    draw_messages()

    # Vẽ UI chung
    btn_exit.draw(screen)
    
    if game_state.phase == game.PHASE_PLAYER_TURNS and game_state.current_turn == 0:
        btn_hit.draw(screen)
        btn_stand.draw(screen)
        
    if game_state.phase == game.PHASE_GAME_OVER:
        # Vẽ lớp phủ tối mờ
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        ui.draw_text(screen, "VÁN ĐẤU KẾT THÚC", large_font, (255, 215, 0), (WIDTH//2, HEIGHT//2 - 50), center=True)
        btn_next.draw(screen)
        
    # Vẽ trạng thái
    if game_state.phase == game.PHASE_PLAYER_TURNS:
        curr_name = "Bạn" if game_state.current_turn == 0 else f"Bot {game_state.current_turn}"
        ui.draw_text(screen, f"Lượt của: {curr_name}", font, settings.WHITE, (20, 20))
    elif game_state.phase == game.PHASE_DEALER_TURN:
        ui.draw_text(screen, "Lượt của: Nhà Cái", font, settings.WHITE, (20, 20))
    elif game_state.phase == game.PHASE_DEAL:
        ui.draw_text(screen, "Đang chia bài...", font, settings.WHITE, (20, 20))

    pygame.display.flip()
    clock.tick(settings.FPS)

pygame.quit()

if "--from-lobby" not in sys.argv:
    import subprocess
    main_py_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")
    subprocess.Popen([sys.executable, main_py_path], cwd=os.path.dirname(main_py_path))
sys.exit()
