import pygame
import random
import math
import sys
import os

# Đảm bảo có thể import từ common và tienlen
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import deck
from tienlen import rules
from tienlen import ai
from common import ui
from common import animation
from common import settings
from tienlen import game
from common import save

pygame.init()

try:
    pygame.mixer.init()
except:
    pass

sounds = {}
try:
    sounds['play'] = pygame.mixer.Sound('assets/sounds/play.wav')
    sounds['deal'] = pygame.mixer.Sound('assets/sounds/deal.wav')
    sounds['win'] = pygame.mixer.Sound('assets/sounds/win.wav')
    sounds['lose'] = pygame.mixer.Sound('assets/sounds/lose.wav')
    sounds['skip'] = pygame.mixer.Sound('assets/sounds/skip.wav')
    sounds['chat'] = pygame.mixer.Sound('assets/sounds/chat.wav')
    
    # Giảm âm lượng để tránh bị chói tai
    for s in sounds.values():
        s.set_volume(0.3)
except:
    class DummySound:
        def play(self): pass
    sounds = {k: DummySound() for k in ['play', 'deal', 'win', 'lose', 'skip', 'chat']}

def play_sound(name):
    if name in sounds:
        sounds[name].play()

# =====================
# Cấu hình
# =====================
WIDTH = settings.WIDTH
HEIGHT = settings.HEIGHT

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tiến Lên")

# =====================
# Background
# =====================
# Tải ảnh nền chính của game (game_table_bg.png)
try:
    background = pygame.image.load("assets/game_table_bg.png").convert()
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
except (pygame.error, FileNotFoundError):
    print("Lỗi: Không tìm thấy file 'assets/game_table_bg.png'. Sử dụng nền mặc định.")
    # Fallback nếu không tìm thấy ảnh
    background = pygame.Surface((WIDTH, HEIGHT)) # Tạo một Surface mới
    background.fill((0, 100, 0)) # Nền xanh lá cây đơn giản

# Tải ảnh nền màn hình bắt đầu (lobby_bg.png)
try:
    start_background = pygame.image.load("assets/lobby_bg.png").convert()
    start_background = pygame.transform.scale(start_background, (WIDTH, HEIGHT))
except (pygame.error, FileNotFoundError):
    print("Lỗi: Không tìm thấy file 'assets/lobby_bg.png'. Sử dụng nền mặc định.")
    start_background = pygame.Surface((WIDTH, HEIGHT))
    start_background.fill((0, 100, 0))

# =====================
# Tải ảnh lá bài
# =====================
card_images = {}
def load_card_images():
    suit_names = {'♠': 'spades', '♣': 'clubs', '♦': 'diamonds', '♥': 'hearts'}

    for v in deck.VALUES:
        for s in deck.SUITS:
            # Tạo tên file theo định dạng: chất_giá trị.png (VD: spades_A.png, clubs_2.png)
            filename = f"assets/cards/{suit_names[s]}_{v}.png"
            try:
                img = pygame.image.load(filename).convert_alpha()
                card_images[v+s] = pygame.transform.smoothscale(img, settings.CARD_SIZE)
            except (pygame.error, FileNotFoundError):
                pass
    
    # Tải ảnh mặt sau bài cho Bot
    try: #
        back_img = pygame.image.load("assets/cards/back_dark.png").convert_alpha()
        card_images['back'] = pygame.transform.smoothscale(back_img, settings.CARD_SIZE)
        card_images['back_bot_top'] = pygame.transform.smoothscale(back_img, settings.BOT_CARD_SIZE)
        card_images['back_bot_side'] = pygame.transform.rotate(card_images['back_bot_top'], 90)
    except (pygame.error, FileNotFoundError):
        pass

load_card_images()

# =====================
# Tải Avatars & Emotes
# =====================
avatars = {}
emotes = {}
try:
    # 64x64 cho Avatar
    avatars['player'] = pygame.transform.smoothscale(pygame.image.load("assets/avatar_player.png").convert_alpha(), (70, 70))
    avatars['bot'] = pygame.transform.smoothscale(pygame.image.load("assets/avatar_bot.png").convert_alpha(), (64, 64))
    
    # 48x48 cho Emote
    emotes['tomato'] = pygame.transform.smoothscale(pygame.image.load("assets/emote_tomato.png").convert_alpha(), (48, 48))
    emotes['beer'] = pygame.transform.smoothscale(pygame.image.load("assets/emote_beer.png").convert_alpha(), (48, 48))
except Exception as e:
    print("Không tải được assets avatar/emote:", e)

# =====================
# Font
# =====================
# Sử dụng danh sách font hỗ trợ tiếng Việt tốt nhất trên nhiều hệ điều hành
VIETNAMESE_FONTS = "segoeui,arial,tahoma,verdana"
font = pygame.font.SysFont(VIETNAMESE_FONTS, 26, bold=True)
small_font = pygame.font.SysFont(VIETNAMESE_FONTS, 20, bold=True)
# Sử dụng Consolas, kích thước lớn hơn và không in đậm để số 5 và 6 khác biệt rõ rệt
card_font = pygame.font.SysFont("consolas,monospace", 32, bold=False)
title_font = pygame.font.SysFont(VIETNAMESE_FONTS, 32, bold=True)

# =====================
# FPS
# =====================
clock = pygame.time.Clock()
game_state = game.GameState(font, small_font)
card_anim = animation.CardAnimation(duration=settings.ANIMATION_DURATION)
deal_anim = animation.DealAnimation()
particle_system = animation.ParticleSystem()
floating_texts = []
active_emotes = []
avatar_rects = {} # Lưu vị trí avatar để click ném Emote
emote_menu_target = None # Trạng thái đang mở menu emote cho ai (-1 nếu đóng)

def draw_avatar_with_timer(screen, player_idx, center_pos, name, card_count):
    is_turn = (game_state.current_turn == player_idx) and not game_state.game_over and not getattr(deal_anim, 'active', False)
    elapsed = pygame.time.get_ticks() - getattr(game_state, 'turn_start_time', pygame.time.get_ticks()) if is_turn else 0
    total_time = 15000 if player_idx == 0 else settings.BOT_THINK_TIME
    
    av_img = avatars.get('player' if player_idx == 0 else 'bot')
    if av_img:
        av_rect = av_img.get_rect(center=center_pos)
        screen.blit(av_img, av_rect)
        radius = av_img.get_width() // 2 + 5
    else:
        radius = 35
        av_rect = pygame.Rect(0,0, radius*2, radius*2)
        av_rect.center = center_pos
        pygame.draw.circle(screen, settings.GRAY, center_pos, radius)
    
    # Lưu lại để bắt event click
    avatar_rects[player_idx] = av_rect

    if is_turn:
        progress = max(0, min(1.0, elapsed / total_time))
        color = (46, 204, 113) # Green
        if progress > 0.6: color = (255, 215, 0) # Gold
        if progress > 0.8: color = (231, 76, 60) # Red
        
        rect = pygame.Rect(center_pos[0] - radius, center_pos[1] - radius, radius*2, radius*2)
        start_angle = math.pi / 2
        end_angle = math.pi / 2 + (1 - progress) * 2 * math.pi
        if end_angle < start_angle: end_angle += 2*math.pi
        pygame.draw.arc(screen, color, rect, start_angle, end_angle, 5)
        
    y_offset = center_pos[1] + radius + 10
    ui.draw_text(screen, name, small_font, (255, 215, 0) if is_turn else settings.WHITE, (center_pos[0], y_offset), center=True)
    if player_idx != 0:
        ui.draw_text(screen, f"{card_count} lá", small_font, settings.WHITE, (center_pos[0], y_offset + 22), center=True)

# Trạng thái màn hình
SCREEN_START = 0
SCREEN_GAME = 1
current_screen = SCREEN_START

# Khởi động hiệu ứng chia bài ngay khi vào game
center_pos = (WIDTH // 2 - 35, HEIGHT // 2 - 50)
def get_target_positions(num_players):
    if num_players == 2:
        return [((WIDTH - 13*40)//2, 560), (WIDTH // 2, 15)]
    return [
        ((WIDTH - 13*40)//2, 560), (15, HEIGHT // 2), 
        (WIDTH // 2, 15), (WIDTH - 80, HEIGHT // 2)
    ]
player_target_positions = get_target_positions(settings.NUM_PLAYERS)

play_button = ui.Button(WIDTH // 2 - 250, 460, 150, 50, "ĐÁNH", settings.GREEN, font)
skip_button = ui.Button(WIDTH // 2 + 100, 460, 150, 50, "BỎ LƯỢT", settings.RED, font)
continue_button = ui.Button(WIDTH // 2 - 90, HEIGHT // 2 + 95, 180, 55, "CHƠI TIẾP", settings.GREEN, font)
start_button = ui.Button(WIDTH // 2 - 100, HEIGHT // 2 + 50, 220, 60, "BẮT ĐẦU", settings.GREEN, title_font)
exit_button = ui.Button(WIDTH - 140, 20, 120, 45, "✖ THOÁT", (180, 50, 50), small_font, border_radius=8)

mode_4_button = ui.Button(WIDTH // 2 - 160, HEIGHT // 2 - 20, 150, 45, "4 NGƯỜI", settings.GREEN, font)
mode_2_button = ui.Button(WIDTH // 2 + 10, HEIGHT // 2 - 20, 150, 45, "SOLO 1VS1", settings.GRAY, font)
bot_diff_button = ui.Button(WIDTH // 2 - 75, HEIGHT // 2 + 30, 150, 45, "BOT: KHÓ", settings.RED, font)

try:
    game_logo = pygame.image.load("assets/logo.png").convert_alpha()
    logo_w, logo_h = game_logo.get_size()
    scale = 220 / max(logo_w, logo_h) # Thu nhỏ logo lại để không choán chỗ
    game_logo = pygame.transform.smoothscale(game_logo, (int(logo_w * scale), int(logo_h * scale)))
except:
    game_logo = None
confirm_yes_button = ui.Button(WIDTH // 2 - 130, HEIGHT // 2 + 30, 120, 50, "CÓ", (46, 204, 113), font, border_radius=8)
confirm_no_button = ui.Button(WIDTH // 2 + 10, HEIGHT // 2 + 30, 120, 50, "KHÔNG", (231, 76, 60), font, border_radius=8)
show_exit_confirmation = False

# Cài đặt âm thanh
sound_enabled = True
sound_button = ui.Button(WIDTH - 270, 20, 120, 45, "🔊 BẬT ÂM", (46, 204, 113), small_font, border_radius=8)

def toggle_sound():
    global sound_enabled
    sound_enabled = not sound_enabled
    if sound_enabled:
        sound_button.text = "🔊 BẬT ÂM"
        sound_button.color = (46, 204, 113) # GREEN
        try: pygame.mixer.music.set_volume(0.8)
        except: pass
        for s in sounds.values():
            try: s.set_volume(0.3)
            except: pass
    else:
        sound_button.text = "🔇 TẮT ÂM"
        sound_button.color = (100, 100, 100) # GRAY
        try: pygame.mixer.music.set_volume(0)
        except: pass
        for s in sounds.values():
            try: s.set_volume(0)
            except: pass

# Biến cho ô nhập tên
input_name = game_state.player_name # Tên người chơi hiện tại
input_active = False
composition = "" # Biến tạm để chứa chữ đang gõ (chưa xong dấu)
input_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 20, 300, 50)
cursor_blink_timer = pygame.time.get_ticks()
cursor_visible = True

def start_card_animation(cards, player_idx):
    hand_len = len(game_state.player_hands[player_idx])
    
    # Xác định điểm bắt đầu dựa trên hướng của người chơi
    if player_idx == 0: 
        # Người chơi (Dưới)
        start_x = (WIDTH - hand_len * 40) // 2
        try:
            idx = game_state.player_hands[0].index(cards[0])
            start_pos = (start_x + idx * 40, 520)
        except ValueError:
            start_pos = (WIDTH // 2 - 35, 520)
    elif player_idx == 1: 
        # Bot 1 (Trái)
        start_y = (HEIGHT - hand_len * 20) // 2
        start_pos = (15, start_y + (hand_len // 2) * 20)
    elif player_idx == 2: 
        # Bot 2 (Trên)
        start_x = (WIDTH - hand_len * 20) // 2
        start_pos = (start_x + (hand_len // 2) * 20, 15)
    else: 
        # Bot 3 (Phải)
        start_y = (HEIGHT - hand_len * 20) // 2
        start_pos = (WIDTH - 80, start_y + (hand_len // 2) * 20)

    # Tính toán vị trí kết thúc động để căn giữa bộ bài
    num_cards_in_move = len(cards)
    total_width_of_animated_cards = (num_cards_in_move - 1) * 30 + settings.CARD_SIZE[0]
    end_x_centered = WIDTH // 2 - total_width_of_animated_cards // 2
    end_pos = (end_x_centered, HEIGHT // 2 - 50)
    card_anim.start(cards, player_idx, start_pos, end_pos)

# =====================
# Game Loop
# =====================
exit_timer = 0
running = True
mouse_pos = (0, 0)
prev_game_over = False

def play_lobby_bgm():
    try:
        pygame.mixer.music.load('assets/sounds/lobby_bgm.wav')
        pygame.mixer.music.set_volume(0.8)
        pygame.mixer.music.play(-1)
    except:
        pass

play_lobby_bgm()

while running:
    mouse_pos = pygame.mouse.get_pos()

    # -----------------
    # Sự kiện
    # -----------------
    if current_screen == SCREEN_START:
        # Hiệu ứng phát sáng nhấp nháy cho nút BẮT ĐẦU
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2  # Dao động từ 0 đến 1
        # Làm màu YELLOW sáng hơn dựa trên pulse
        start_button.color = tuple(min(255, int(c + (255 - c) * 0.4 * pulse)) for c in settings.YELLOW)
        
        start_button.update(mouse_pos)
        exit_button.update(mouse_pos)
        sound_button.update(mouse_pos)
        # Vẽ ảnh nền lung linh của bạn
        screen.blit(start_background, (0, 0))
        
        # Vẽ logo hoặc tiêu đề fallback
        RIGHT_CENTER_X = 900
        if game_logo:
            logo_rect = game_logo.get_rect(center=(RIGHT_CENTER_X, 160))
            screen.blit(game_logo, logo_rect)
        else:
            ui.draw_text(screen, "TIẾN LÊN MIỀN NAM", title_font, settings.WHITE, (RIGHT_CENTER_X, 160), center=True)

        # --- Vẽ Bảng Vàng (Leaderboard) tự động cập nhật theo tên đang gõ ---
        all_player_scores_data = save.load_all_player_scores()
        current_typing_name = (input_name + composition).strip().upper() or "BẠN"
        
        # Sắp xếp toàn bộ danh sách điểm số lưu trong file
        full_leaderboard = sorted(all_player_scores_data.items(), key=lambda x: x[1], reverse=True)

        # Lấy Top 4 người cao điểm nhất
        display_entries = full_leaderboard[:4]
        
        # Kiểm tra xem cái tên đang gõ có nằm trong Top 4 không
        typing_name_in_top_4 = False
        for name, _ in display_entries:
            if name == current_typing_name:
                typing_name_in_top_4 = True
                break
        
        # Nếu tên đang gõ KHÔNG nằm trong Top 4, hiển thị nó ở dòng thứ 5
        if not typing_name_in_top_4:
            # Lấy điểm số cũ từ file (nếu có), nếu không có thì mặc định là 0
            typing_score = all_player_scores_data.get(current_typing_name, 0)
            display_entries.append((current_typing_name, typing_score))

        board_rect = pygame.Rect(80, 160, 380, 420)
        
        # Vẽ nền panel mờ ảo
        s_board = pygame.Surface((board_rect.width, board_rect.height), pygame.SRCALPHA)
        s_board.fill((0, 0, 0, 170)) 
        screen.blit(s_board, board_rect.topleft)
        
        # Viền kép cho sang trọng
        pygame.draw.rect(screen, settings.YELLOW, board_rect, 2, border_radius=15)
        pygame.draw.rect(screen, settings.WHITE, board_rect.inflate(-4, -4), 1, border_radius=12)

        # Tiêu đề bảng
        ui.draw_text(screen, "BẢNG VÀNG", font, settings.YELLOW, (board_rect.centerx, board_rect.y + 30), center=True)
        pygame.draw.line(screen, (150, 150, 150), (board_rect.x + 30, board_rect.y + 65), (board_rect.right - 30, board_rect.y + 65), 1)

        # Hiển thị các dòng trong bảng
        for i, (p_name, score) in enumerate(display_entries):
            # Màu sắc: Top 1 màu Vàng, Tên đang gõ màu Xanh Lá, còn lại màu Trắng
            is_current = (p_name == current_typing_name)
            p_color = settings.YELLOW if i == 0 else (settings.GREEN if is_current else settings.WHITE)
            
            y_offset = board_rect.y + 85 + i * 48
            rank_str = f"#{i+1}"
            ui.draw_text(screen, rank_str, small_font, p_color, (board_rect.x + 20, y_offset))
            ui.draw_text(screen, p_name, small_font, p_color, (board_rect.x + 65, y_offset))
            
            # Vẽ điểm số căn lề phải
            score_surf = small_font.render(str(score), True, p_color)
            screen.blit(score_surf, (board_rect.right - score_surf.get_width() - 20, y_offset))
            if i >= 4: break # Chỉ vẽ tối đa 5 dòng

        # --- PANEL ĐĂNG NHẬP (HỒ SƠ NGƯỜI CHƠI) ---
        profile_rect = pygame.Rect(RIGHT_CENTER_X - 180, 460, 360, 100)
        s_profile = pygame.Surface((profile_rect.width, profile_rect.height), pygame.SRCALPHA)
        s_profile.fill((0, 0, 0, 160))
        screen.blit(s_profile, profile_rect.topleft)
        pygame.draw.rect(screen, (255, 215, 0), profile_rect, 2, border_radius=15)
        
        # Tiêu đề Panel
        ui.draw_text(screen, "HỒ SƠ CỦA BẠN", small_font, (255, 215, 0), (profile_rect.centerx, profile_rect.y + 15), center=True)
        
        # Ô nhập tên
        input_rect.centerx = profile_rect.centerx
        input_rect.y = profile_rect.y + 40
        input_rect.width = 300
        input_rect.height = 40
        
        box_color = settings.WHITE if input_active else (220, 220, 220)
        pygame.draw.rect(screen, box_color, input_rect, border_radius=8)
        pygame.draw.rect(screen, (100, 100, 100) if not input_active else settings.BLACK, input_rect, 2, border_radius=8)
        
        # Hiển thị kết hợp tên đã gõ xong + chữ đang gõ dở
        display_text = (input_name + composition) if (input_name + composition) else "Nhập tên..."
        text_color = settings.BLACK if (input_name + composition) else settings.GRAY
        txt_surf = font.render(display_text, True, text_color)
        
        # Căn giữa chữ trong ô nhập
        text_x = input_rect.x + (input_rect.width - txt_surf.get_width()) // 2
        text_y = input_rect.y + (input_rect.height - txt_surf.get_height()) // 2
        screen.blit(txt_surf, (text_x, text_y))

        # Vẽ con trỏ nhấp nháy
        if input_active and cursor_visible:
            cursor_x = text_x + txt_surf.get_width() + 2
            pygame.draw.line(screen, settings.BLACK, (cursor_x, input_rect.y + 8),
                             (cursor_x, input_rect.bottom - 8), 2)
        
        # Cập nhật trạng thái nhấp nháy của con trỏ
        if pygame.time.get_ticks() - cursor_blink_timer > 500:
            cursor_visible = not cursor_visible
            cursor_blink_timer = pygame.time.get_ticks()

        # Vẽ nút BẮT ĐẦU bên dưới ô nhập tên
        start_button.rect.centerx = RIGHT_CENTER_X
        start_button.rect.y = 590
        start_button.draw(screen)

        # Cập nhật và vẽ các nút chế độ chơi
        mode_4_button.color = settings.GREEN if settings.NUM_PLAYERS == 4 else settings.GRAY
        mode_2_button.color = settings.GREEN if settings.NUM_PLAYERS == 2 else settings.GRAY
        
        mode_4_button.rect.centerx = RIGHT_CENTER_X - 90
        mode_4_button.rect.y = 340
        mode_2_button.rect.centerx = RIGHT_CENTER_X + 90
        mode_2_button.rect.y = 340
        
        mode_4_button.update(mouse_pos)
        mode_2_button.update(mouse_pos)
        mode_4_button.draw(screen)
        mode_2_button.draw(screen)
        
        # Cập nhật và vẽ nút độ khó Bot
        if settings.BOT_DIFFICULTY == "HARD":
            bot_diff_button.text = "BOT: KHÓ"
            bot_diff_button.color = settings.RED
        else:
            bot_diff_button.text = "BOT: DỄ"
            bot_diff_button.color = settings.GRAY
            
        bot_diff_button.rect.centerx = RIGHT_CENTER_X
        bot_diff_button.rect.y = 400
        bot_diff_button.update(mouse_pos)
        bot_diff_button.draw(screen)
        
        # Thêm text hướng dẫn chế độ chơi
        ui.draw_text(screen, "CHỌN CHẾ ĐỘ:", small_font, settings.WHITE, (RIGHT_CENTER_X, 310), center=True)

        # Vẽ nút THOÁT trên sảnh chờ
        exit_button.rect.x = WIDTH - 140
        exit_button.rect.y = 20
        exit_button.draw(screen)
        
        # Vẽ nút ÂM THANH
        sound_button.rect.x = WIDTH - 270
        sound_button.rect.y = 20
        sound_button.draw(screen)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                
                # Kiểm tra click vào Menu Emote
                if emote_menu_target is not None:
                    target_rect = avatar_rects.get(emote_menu_target)
                    if target_rect:
                        mx, my = mouse_pos
                        # Vùng nút Tomato
                        if target_rect.right <= mx <= target_rect.right + 50 and target_rect.top <= my <= target_rect.top + 50:
                            if 'tomato' in emotes:
                                active_emotes.append(animation.EmoteAnimation(emotes['tomato'], avatar_rects[0].center, target_rect.center))
                                play_sound('play') # Có thể thay bằng tiếng ném
                            emote_menu_target = None
                            continue
                        # Vùng nút Beer
                        elif target_rect.right <= mx <= target_rect.right + 50 and target_rect.top + 60 <= my <= target_rect.top + 110:
                            if 'beer' in emotes:
                                active_emotes.append(animation.EmoteAnimation(emotes['beer'], avatar_rects[0].center, target_rect.center))
                                play_sound('play')
                            emote_menu_target = None
                            continue
                    
                    # Nếu click ra ngoài, đóng menu
                    emote_menu_target = None

                # Kiểm tra click vào Avatar để mở menu Emote
                clicked_avatar = False
                for idx, rect in avatar_rects.items():
                    if idx != 0 and rect.collidepoint(mouse_pos):
                        emote_menu_target = idx
                        clicked_avatar = True
                        break
                
                if clicked_avatar:
                    continue

                if input_rect.collidepoint(event.pos):
                    input_active = True
                    pygame.key.start_text_input() # Kích hoạt bộ gõ
                    if input_name == "BẠN" or input_name == "": # Tự động xóa tên mặc định để người dùng gõ luôn
                        input_name = ""
                else:
                    # Nếu nhấn ra ngoài, chốt luôn phần chữ đang gõ dở vào tên
                    if input_active and composition:
                        input_name += composition
                        composition = ""
                    
                    input_active = False
                    pygame.key.stop_text_input()
                
                # Luôn cho phép bấm nút Bắt đầu
                if start_button.handle_click(event.pos):
                    final_name = (input_name + composition).strip().upper()
                    new_name = final_name if final_name else "BẠN"
                    game_state.change_player_name(new_name)
                    input_name = game_state.player_name # Đồng bộ lại ô nhập liệu
                    current_screen = SCREEN_GAME
                    try: pygame.mixer.music.fadeout(1000)
                    except: pass
                    play_sound('deal')
                    deal_anim.start(center_pos, player_target_positions)

                if mode_4_button.handle_click(event.pos):
                    settings.NUM_PLAYERS = 4
                    player_target_positions = get_target_positions(4)
                    game_state.reset_game(is_first=True) # Reset để thay đổi số người chơi
                if mode_2_button.handle_click(event.pos):
                    settings.NUM_PLAYERS = 2
                    player_target_positions = get_target_positions(2)
                    game_state.reset_game(is_first=True) # Reset để thay đổi số người chơi
                if bot_diff_button.handle_click(event.pos):
                    settings.BOT_DIFFICULTY = "EASY" if settings.BOT_DIFFICULTY == "HARD" else "HARD"

                if exit_button.handle_click(event.pos):
                    running = False
                if sound_button.handle_click(event.pos):
                    toggle_sound()

            if input_active:
                if event.type == pygame.TEXTEDITING:
                    # Cập nhật nội dung đang gõ dở (ví dụ: đang gõ chữ 'a' để chờ gõ tiếp dấu 's')
                    composition = event.text
                if event.type == pygame.TEXTINPUT:
                    # Sử dụng TEXTINPUT để nhận ký tự văn bản chuẩn xác hơn
                    if len(input_name) + len(event.text) <= 15:
                        input_name += event.text
                    composition = "" # Reset chữ tạm sau khi đã nhập thành công
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        input_name = input_name[:-1]
                    elif event.key == pygame.K_RETURN: # Nhấn Enter để vào game luôn
                        final_name = (input_name + composition).strip().upper()
                        new_name = final_name if final_name else "BẠN"
                        game_state.change_player_name(new_name)
                        input_name = game_state.player_name # Đồng bộ lại ô nhập liệu
                        current_screen = SCREEN_GAME
                        play_sound('deal')
                        deal_anim.start(center_pos, player_target_positions)
                        input_active = False
                        composition = ""
                        pygame.key.stop_text_input()
        
        pygame.display.flip()
        clock.tick(settings.FPS)
        continue

    if not deal_anim.active:
        game_state.handle_first_move_logic()

    # Cập nhật trạng thái hover cho tất cả các nút trong game
    play_button.update(mouse_pos)
    skip_button.update(mouse_pos)
    continue_button.update(mouse_pos)
    exit_button.update(mouse_pos)
    sound_button.update(mouse_pos)
    confirm_yes_button.update(mouse_pos)
    confirm_no_button.update(mouse_pos)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if deal_anim.active: continue # Khóa tương tác khi đang chia bài

        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()

            # Xử lý khi đang hiện hộp thoại xác nhận thoát
            if show_exit_confirmation:
                if confirm_yes_button.handle_click((mouse_x, mouse_y)):
                    current_screen = SCREEN_START
                    play_lobby_bgm()
                    game_state.reset_game(is_first=True)
                    input_name = game_state.player_name # Đồng bộ lại tên khi quay về màn hình bắt đầu
                    show_exit_confirmation = False
                elif confirm_no_button.handle_click((mouse_x, mouse_y)):
                    show_exit_confirmation = False
                continue

            # Xử lý nút THOÁT (Quay lại màn hình bắt đầu)
            if exit_button.handle_click((mouse_x, mouse_y)):
                show_exit_confirmation = True
            elif sound_button.handle_click((mouse_x, mouse_y)):
                toggle_sound()
                continue

            # Xử lý nút "Chơi lại" khi game kết thúc
            if game_state.game_over:
                if continue_button.handle_click((mouse_x, mouse_y)):
                    game_state.reset_game(is_first=False) # Bắt đầu ván mới, không phải ván đầu tiên của phiên
                    game_state.game_over = False
                    game_state.special_combo_message = None
                    game_state.special_combo_timer = 0
                    play_sound('deal')
                    deal_anim.start(center_pos, player_target_positions) # Chạy lại hiệu ứng chia bài
                    exit_timer = 0 # Reset timer
                continue # Không xử lý các sự kiện khác nếu đang ở màn hình kết thúc game

            # Kiểm tra xem người chơi có đang thực hiện "Chặt tự do" (nhảy vào chặt dù chưa tới lượt hoặc đã bỏ lượt)
            is_jump_in = False
            if game_state.selected_cards:
                sel_info = rules.get_combination_info(game_state.selected_cards)
                if sel_info[0] in [rules.FOUR_PAIR_STRAIGHT, rules.FIVE_PAIR_STRAIGHT]:
                    # Khi chặt tự do (jump-in), ta so sánh bộ bài đang chọn với bộ bài đang nằm trên bàn (nếu có)
                    # Ngay cả khi chính mình là người vừa đánh bộ bài đó trên bàn (ví dụ đánh 2 rồi tự chặt bằng tứ quý)
                    current_played = game_state.played_cards if game_state.last_player_index != -1 else []
                    if current_played and rules.compare_combinations(sel_info, rules.get_combination_info(current_played)):
                        is_jump_in = True

            if (game_state.current_turn == 0 or is_jump_in) and not card_anim.active:
                # Kiểm tra bấm nút ĐÁNH
                if play_button.handle_click((mouse_x, mouse_y)):
                    # Logic Chặt tự do: Nếu có hàng đặc biệt, có thể đánh kể cả khi đã bỏ lượt
                    selected_info = rules.get_combination_info(game_state.selected_cards) # Lấy thông tin bộ bài đang chọn
                    is_special_cut = selected_info[0] in [rules.FOUR_PAIR_STRAIGHT, rules.FIVE_PAIR_STRAIGHT] # Chỉ 4, 5 đôi thông mới là special cut
                    
                    # MỘT VÒNG MỚI chỉ bắt đầu khi last_player_index == -1 (sau khi mọi người bỏ lượt và game.py đã reset vòng)
                    # Khi đó, ta so sánh bộ bài đánh ra với danh sách rỗng [] để được phép đánh tùy ý.
                    is_leader = game_state.last_player_index == -1
                    current_played = game_state.played_cards if not is_leader else []

                    # Chỉ bắt buộc đánh 3 bích nếu là ván đầu tiên của cả phiên chơi
                    can_play = rules.is_valid_move(game_state.selected_cards, current_played, game_state.is_first_move and game_state.is_first_game)
                    
                    if game_state.passed_players[0] and not is_special_cut:
                        can_play = False

                    if can_play:
                        game_state.current_turn = 0 # Chuyển lượt về cho người chơi nếu thực hiện chặt tự do
                        game_state.passed_players[0] = False # Quay lại vòng nếu thực hiện chặt
                        # Sắp xếp bài trước khi đánh để hiển thị đúng luật và đẹp hơn trên bàn
                        move = rules.sort_cards(list(game_state.selected_cards))
                        
                        # Bắt đầu hiệu ứng bay bài TRƯỚC khi xóa bài khỏi tay
                        play_sound('play')
                        start_card_animation(move, 0)
                        
                        for card in game_state.selected_cards:
                            game_state.player_hands[0].remove(card)
                        game_state.selected_cards = []
                    else:
                        game_state.special_combo_message = "Nước đi không hợp lệ!"
                        game_state.special_combo_timer = pygame.time.get_ticks()
                        game_state.selected_cards = [] # Clear selection if invalid
                    # Nếu không thể đánh thì không làm gì cả
                    continue

                # Kiểm tra bấm nút BỎ LƯỢT
                if skip_button.handle_click((mouse_x, mouse_y)):
                    game_state.passed_players[0] = True
                    game_state.selected_cards = []
                    game_state.game_message = "Bạn bỏ lượt"
                    floating_texts.append(animation.FloatingText("Bỏ lượt", (WIDTH//2, 500), settings.RED, font))
                    play_sound('skip')
                    game_state.next_turn()
                    continue

                # Chọn bài trên tay người chơi bằng cách click
                if game_state.current_turn == 0 and not game_state.game_over:
                    player_hand = game_state.player_hands[0]
                    start_x = (WIDTH - len(player_hand) * 40) // 2
                    
                    # Duyệt ngược từ phải sang trái (lá trên cùng trước) để click chính xác hơn
                    for i in range(len(player_hand) - 1, -1, -1):
                        card = player_hand[i]
                        is_selected = card in game_state.selected_cards
                        
                        x = start_x + i * 40
                        y = 520 if is_selected else 560
                        
                        # Tính toán rect click khớp với hiệu ứng phóng to (Scale 1.1x) và Hover
                        w, h = settings.CARD_SIZE
                        draw_x, draw_y = x, y
                        
                        if is_selected:
                            w, h = int(w * 1.1), int(h * 1.1)
                            draw_x = x - (w - settings.CARD_SIZE[0]) // 2
                            draw_y = y - (h - settings.CARD_SIZE[1])
                        
                        # Kiểm tra hover (nhích lên 15px) để rect click đi theo lá bài
                        temp_rect = pygame.Rect(draw_x, draw_y, w, h)
                        if temp_rect.collidepoint(mouse_x, mouse_y) and not card_anim.active:
                            draw_y -= 15
                        
                        final_rect = pygame.Rect(draw_x, draw_y, w, h)
                        if final_rect.collidepoint(mouse_x, mouse_y):
                            if is_selected:
                                game_state.selected_cards.remove(card)
                            else:
                                game_state.selected_cards.append(card)
                            break

    # Kiểm tra thắng cuộc (Cập nhật liên tục để dừng logic khi có người hết bài)
    if not game_state.game_over:
        for i, hand in enumerate(game_state.player_hands):
            if len(hand) == 0:
                game_state.update_final_scores(i)
                exit_timer = pygame.time.get_ticks()
                break

    # Xử lý lượt của Bot (chỉ khi đã chia bài xong)
    if not game_state.game_over and game_state.current_turn != 0 and running and not card_anim.active and not deal_anim.active:
        current_time = pygame.time.get_ticks()
        if current_time - game_state.bot_timer > settings.BOT_THINK_TIME:
            game_state.bot_play(start_card_animation)

    # Xử lý đếm ngược cho Người chơi (Turn 0) (chỉ khi đã chia bài xong)
    if not game_state.game_over and game_state.current_turn == 0 and not card_anim.active and not deal_anim.active and running:
        elapsed = pygame.time.get_ticks() - game_state.bot_timer
        if elapsed >= settings.PLAYER_TURN_LIMIT:
            # Tự động bỏ lượt khi hết 15 giây
            game_state.passed_players[0] = True
            game_state.selected_cards = []
            game_state.game_message = "Hết thời gian! Bạn tự động bỏ lượt."
            game_state.next_turn()

    deal_anim.update()
    # Xử lý Logic Hoạt ảnh
    anim_result = card_anim.update()
    if anim_result:
        # Kiểm tra xem có phải hành động "Chặt" (Special Combo beat something) không trước khi cập nhật bài đã đánh
        if game_state.played_cards:
            l_info = rules.get_combination_info(game_state.played_cards)
            n_info = rules.get_combination_info(anim_result['cards'])
            specials = [rules.THREE_PAIR_STRAIGHT, rules.FOUR_OF_A_KIND, rules.FOUR_PAIR_STRAIGHT, rules.FIVE_PAIR_STRAIGHT]
            
            if n_info[0] in specials and rules.compare_combinations(n_info, l_info):
                # Định nghĩa tên các bộ bài để hiển thị
                c_names = {rules.THREE_PAIR_STRAIGHT: "3 ĐÔI THÔNG", rules.FOUR_OF_A_KIND: "TỨ QUÝ", 
                           rules.FOUR_PAIR_STRAIGHT: "4 ĐÔI THÔNG", rules.FIVE_PAIR_STRAIGHT: "5 ĐÔI THÔNG"}
                
                # Xác định đối tượng bị chặt
                t_name = "BÀI"
                if l_info[0] == rules.SINGLE and rules.VALUES[l_info[1]//4] == '2': t_name = "HEO"
                elif l_info[0] == rules.PAIR and rules.VALUES[l_info[1]//4] == '2': t_name = "ĐÔI HEO"
                elif l_info[0] in c_names: t_name = c_names[l_info[0]]
                
                game_state.special_combo_message = f"{c_names[n_info[0]]} CHẶT {t_name}!"
                game_state.special_combo_timer = pygame.time.get_ticks()
                
                # Gọi âm thanh Chặt và tạo hiệu ứng particle
                if 'chat' in sounds:
                    sounds['chat'].play()
                
                # Tạo hạt (particles) ngay giữa màn hình
                particle_system.emit((WIDTH // 2, HEIGHT // 2), count=80, color=(255, 50, 50))

        # Hoàn tất thả bài
        game_state.played_cards = anim_result['cards']
        game_state.last_player_index = anim_result['player_idx']
        
        # Nếu người vừa đánh chưa hết bài thì mới chuyển lượt
        if len(game_state.player_hands[anim_result['player_idx']]) > 0:
            if anim_result['player_idx'] == 0: 
                game_state.game_message = "Bạn đã đánh bài"
            game_state.next_turn()

    # -----------------
    # Vẽ giao diện
    # -----------------
    screen.blit(background, (0, 0))

    # Vẽ Thông báo trò chơi ra giữa
    ui.draw_text(screen, game_state.game_message, small_font, settings.YELLOW, (WIDTH // 2, HEIGHT // 2 - 130), center=True)
    
    # Vẽ Thông báo đặc biệt (TỨ QUÝ, CHẶT HEO)
    if getattr(game_state, 'special_combo_message', None):
        elapsed = pygame.time.get_ticks() - getattr(game_state, 'special_combo_timer', 0)
        if elapsed < 2500: # Hiển thị 2.5 giây
            pulse = 1.0 + 0.15 * math.sin(pygame.time.get_ticks() * 0.02)
            hue = (pygame.time.get_ticks() // 3) % 360
            rainbow = pygame.Color(0)
            rainbow.hsva = (hue, 100, 100, 100)
            
            combo_surf = font.render(game_state.special_combo_message, True, rainbow)
            w, h = combo_surf.get_size()
            scaled_w, scaled_h = max(1, int(w * pulse)), max(1, int(h * pulse))
            combo_surf = pygame.transform.smoothscale(combo_surf, (scaled_w, scaled_h))
            combo_rect = combo_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 180))
            
            # Viền đen
            outline = font.render(game_state.special_combo_message, True, settings.BLACK)
            outline = pygame.transform.smoothscale(outline, (scaled_w, scaled_h))
            for dx in [-2, 0, 2]:
                for dy in [-2, 0, 2]:
                    if dx != 0 or dy != 0:
                        screen.blit(outline, (combo_rect.x + dx, combo_rect.y + dy))
            screen.blit(combo_surf, combo_rect)
        else:
            game_state.special_combo_message = None

    # Khu vực thông tin của Bạn (Góc dưới trái)
    # Vẽ badge nền mờ (Tùy chọn, để chữ dễ nhìn hơn)
    p_rect = pygame.Rect(15, HEIGHT - 130, 200, 110)
    p_surf = pygame.Surface((p_rect.width, p_rect.height), pygame.SRCALPHA)
    p_surf.fill((0, 0, 0, 100))
    screen.blit(p_surf, p_rect.topleft)
    pygame.draw.rect(screen, settings.GRAY, p_rect, 1, border_radius=10)
    
    # Vẽ Avatar và Timer cho Bạn
    draw_avatar_with_timer(screen, 0, (60, HEIGHT - 80), game_state.player_name, len(game_state.player_hands[0]))
    ui.draw_text(screen, f"Điểm: {game_state.total_scores[0]}", small_font, settings.WHITE, (120, HEIGHT - 70))

    # Vẽ nút THOÁT GAME ở góc trên bên phải
    exit_button.rect.x = WIDTH - 140
    exit_button.rect.y = 20
    exit_button.draw(screen)
    
    sound_button.rect.x = WIDTH - 270
    sound_button.rect.y = 20
    sound_button.draw(screen)

    # Nếu đang chia bài, vẽ hiệu ứng và tạm dừng vẽ các lá bài trên tay
    if deal_anim.active:
        deal_anim.draw(screen, card_images.get('back', card_images.get('back_bot_top')))
        pygame.display.flip()
        clock.tick(settings.FPS)
        continue

    # Vẽ bài của Bot (Đối diện - Trên)
    top_idx = 2 if settings.NUM_PLAYERS == 4 else 1
    if top_idx < len(game_state.player_hands):
        spacing_top = 25 if game_state.game_over else 20
        start_x2 = (WIDTH - len(game_state.player_hands[top_idx]) * spacing_top) // 2
        for i in range(len(game_state.player_hands[top_idx])):
            bx, by = start_x2 + i * spacing_top, 15
            if not game_state.game_over and 'back_bot_top' in card_images:
                screen.blit(card_images['back_bot_top'], (bx, by))
            elif game_state.game_over:
                card = game_state.player_hands[top_idx][i]
                img = card_images.get(card.id)
                if img:
                    screen.blit(pygame.transform.scale(img, settings.BOT_CARD_SIZE), (bx, by))
                else:
                    pygame.draw.rect(screen, settings.WHITE, (bx, by, *settings.BOT_CARD_SIZE), border_radius=5)
                    color = (255, 0, 0) if card.is_red() else (0, 0, 0)
                    txt = small_font.render(card.id, True, color)
                    screen.blit(txt, (bx + 5, by + 20))
    
            else:
                pygame.draw.rect(screen, settings.BOT_CARD_BACK_COLOR, (bx, by, *settings.BOT_CARD_SIZE), border_radius=5)
                pygame.draw.rect(screen, settings.WHITE, (bx, by, *settings.BOT_CARD_SIZE), 1, border_radius=5)
            
            # Hiệu ứng viền sáng phát quang (Glow)
            if game_state.current_turn == top_idx and not deal_anim.active and not game_state.game_over:
                glow_val = int(180 + 75 * ((math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2))
                glow_color = (100, glow_val, glow_val) # Màu xanh lam nhấp nháy cho Bot
                for thickness in range(1, 3): # Viền mỏng hơn cho Bot
                    glow_rect = pygame.Rect(bx - thickness, by - thickness, settings.BOT_CARD_SIZE[0] + thickness*2, settings.BOT_CARD_SIZE[1] + thickness*2)
                    pygame.draw.rect(screen, glow_color, glow_rect, width=1, border_radius=5 + thickness)
        ui.draw_text(screen, f"BOT {top_idx}", font, settings.WHITE, (WIDTH // 2, 55), center=True)
        ui.draw_text(screen, f"Bot {top_idx}: {len(game_state.player_hands[top_idx])} lá", small_font, settings.WHITE, (WIDTH // 2, 85), center=True)

    if settings.NUM_PLAYERS == 4:
        # Bot 1 (Trái)
        spacing_side = 25 if game_state.game_over else 20
        start_y1 = (HEIGHT - len(game_state.player_hands[1]) * spacing_side) // 2
        for i in range(len(game_state.player_hands[1])):
            bx, by = 15, start_y1 + i * spacing_side
            if not game_state.game_over and 'back_bot_side' in card_images:
                screen.blit(card_images['back_bot_side'], (bx, by))
            elif game_state.game_over:
                card = game_state.player_hands[1][i]
                img = card_images.get(card.id)
                if img:
                    scaled = pygame.transform.scale(img, settings.BOT_CARD_SIZE)
                    rotated = pygame.transform.rotate(scaled, 90)
                    screen.blit(rotated, (bx, by))
                else:
                    pygame.draw.rect(screen, settings.WHITE, (bx, by, settings.BOT_CARD_SIZE[1], settings.BOT_CARD_SIZE[0]), border_radius=5)
                    color = (255, 0, 0) if card.is_red() else (0, 0, 0)
                    txt = small_font.render(card.id, True, color)
                    screen.blit(txt, (bx + 10, by + 10))
    
            else:
                pygame.draw.rect(screen, settings.BOT_CARD_BACK_COLOR, (bx, by, settings.BOT_CARD_SIZE[1], settings.BOT_CARD_SIZE[0]), border_radius=5)
                pygame.draw.rect(screen, settings.WHITE, (bx, by, settings.BOT_CARD_SIZE[1], settings.BOT_CARD_SIZE[0]), 1, border_radius=5)
            
            # Hiệu ứng viền sáng phát quang (Glow) khi đến lượt của Bot 1
            if game_state.current_turn == 1 and not deal_anim.active and not game_state.game_over:
                glow_val = int(180 + 75 * ((math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2))
                glow_color = (glow_val, 100, glow_val) # Màu tím nhấp nháy cho Bot
                for thickness in range(1, 3): # Viền mỏng hơn cho Bot
                    glow_rect = pygame.Rect(bx - thickness, by - thickness, settings.BOT_CARD_SIZE[1] + thickness*2, settings.BOT_CARD_SIZE[0] + thickness*2)
                    pygame.draw.rect(screen, glow_color, glow_rect, width=1, border_radius=5 + thickness)
        # Vẽ Avatar và Timer cho Bot 1
        draw_avatar_with_timer(screen, 1, (60, start_y1 - 50), "BOT 1", len(game_state.player_hands[1]))
    
        # Bot 3 (Phải)
        spacing_side3 = 25 if game_state.game_over else 20
        start_y3 = (HEIGHT - len(game_state.player_hands[3]) * spacing_side3) // 2
        for i in range(len(game_state.player_hands[3])):
            bx, by = WIDTH - 80, start_y3 + i * spacing_side3
            if not game_state.game_over and 'back_bot_side' in card_images:
                screen.blit(card_images['back_bot_side'], (bx, by))
            elif game_state.game_over:
                card = game_state.player_hands[3][i]
                img = card_images.get(card.id)
                if img:
                    scaled = pygame.transform.scale(img, settings.BOT_CARD_SIZE)
                    rotated = pygame.transform.rotate(scaled, 90)
                    screen.blit(rotated, (bx, by))
                else:
                    pygame.draw.rect(screen, settings.WHITE, (bx, by, settings.BOT_CARD_SIZE[1], settings.BOT_CARD_SIZE[0]), border_radius=5)
                    color = (255, 0, 0) if card.is_red() else (0, 0, 0)
                    txt = small_font.render(card.id, True, color)
                    screen.blit(txt, (bx + 10, by + 10))
    
            else:
                pygame.draw.rect(screen, settings.BOT_CARD_BACK_COLOR, (bx, by, settings.BOT_CARD_SIZE[1], settings.BOT_CARD_SIZE[0]), border_radius=5)
                pygame.draw.rect(screen, settings.WHITE, (bx, by, settings.BOT_CARD_SIZE[1], settings.BOT_CARD_SIZE[0]), 1, border_radius=5)
            
            # Hiệu ứng viền sáng phát quang (Glow) khi đến lượt của Bot 3
            if game_state.current_turn == 3 and not deal_anim.active and not game_state.game_over:
                glow_val = int(180 + 75 * ((math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2))
                glow_color = (glow_val, glow_val, 100) # Màu vàng nhấp nháy cho Bot
                for thickness in range(1, 3): # Viền mỏng hơn cho Bot
                    glow_rect = pygame.Rect(bx - thickness, by - thickness, settings.BOT_CARD_SIZE[1] + thickness*2, settings.BOT_CARD_SIZE[0] + thickness*2)
                    pygame.draw.rect(screen, glow_color, glow_rect, width=1, border_radius=5 + thickness)
        # Vẽ Avatar và Timer cho Bot 3
        draw_avatar_with_timer(screen, 3, (WIDTH - 60, start_y3 - 50), "BOT 3", len(game_state.player_hands[3]))

    # Vẽ vùng giữa bàn (Bài đã đánh)
    num_played_cards = len(game_state.played_cards)
    if num_played_cards > 0:
        total_width_of_played_cards = (num_played_cards - 1) * 30 + settings.CARD_SIZE[0]
        start_x_played_cards = WIDTH // 2 - total_width_of_played_cards // 2
        for i, card in enumerate(game_state.played_cards):
            x_p = start_x_played_cards + i * 30
            y_p = HEIGHT // 2 - 50
            if card.id in card_images:
                screen.blit(card_images[card.id], (x_p, y_p))
            else:
                pygame.draw.rect(screen, settings.WHITE, (x_p, y_p, *settings.CARD_SIZE), border_radius=5)
                if card.value != '5': # Bỏ viền đen cho lá số 5
                    pygame.draw.rect(screen, settings.BLACK, (x_p, y_p, *settings.CARD_SIZE), 1, border_radius=5)
                color = (255, 0, 0) if card.is_red() else (0, 0, 0)
                # Vẽ số và chất tách biệt để rõ ràng (Số 5 sẽ không bị dính vào chất)
                val_surf = card_font.render(card.value, True, color)
                screen.blit(val_surf, (x_p + 5, y_p + 2))
                suit_surf = font.render(card.suit, True, color)
                screen.blit(suit_surf, (x_p + settings.CARD_SIZE[0]//2 - suit_surf.get_width()//2, y_p + settings.CARD_SIZE[1]//2 - suit_surf.get_height()//2))

    # Vẽ các lá bài đang bay (Hoạt ảnh)
    if card_anim.active:
        curr_pos = card_anim.get_current_pos()
        progress = card_anim.get_progress()

        for i, card in enumerate(card_anim.cards):
            img = None
            draw_x, draw_y = curr_pos
            
            # Hiệu ứng lật bài cho Bot (Người chơi 0 thì hiện mặt bài ngay)
            if card_anim.player_idx != 0:
                # Tính toán kích thước tăng dần từ BOT_CARD_SIZE lên CARD_SIZE
                start_w, start_h = settings.BOT_CARD_SIZE
                end_w, end_h = settings.CARD_SIZE
                curr_w = start_w + (end_w - start_w) * progress
                curr_h = start_h + (end_h - start_h) * progress
                
                # Khoảng cách giữa các lá bài trong bộ cũng giãn từ 20 lên 30
                curr_spacing = 20 + (30 - 20) * progress
                draw_x += i * curr_spacing

                if progress < 0.5:
                    # Giai đoạn 1: Đang thấy mặt sau, co lại về giữa
                    scale_x = 1.0 - (progress * 2)
                    base_img = card_images.get('back')
                else:
                    # Giai đoạn 2: Lật sang mặt trước, giãn ra từ giữa
                    scale_x = (progress - 0.5) * 2
                    base_img = card_images.get(card.id)
                
                if base_img:
                    width = max(1, int(curr_w * scale_x))
                    img = pygame.transform.scale(base_img, (width, int(curr_h)))
                    # Căn giữa lại lá bài khi co giãn chiều ngang để tạo cảm giác lật tại chỗ
                    draw_x += (curr_w - width) // 2
            else:
                draw_x += i * 30
                img = card_images.get(card.id)

            if img:
                screen.blit(img, (draw_x, draw_y))
            else:
                pygame.draw.rect(screen, settings.WHITE, (draw_x, draw_y, *settings.CARD_SIZE), border_radius=5)

    # Sau khi animation kết thúc, kiểm tra bộ bài vừa đánh để hiển thị thông báo đặc biệt
    if not card_anim.active and game_state.played_cards and game_state.special_combo_message is None:
        combo_type, _, _ = rules.get_combination_info(game_state.played_cards)
        if combo_type == rules.FOUR_OF_A_KIND:
            game_state.special_combo_message = "TỨ QUÝ!"
            game_state.special_combo_timer = pygame.time.get_ticks()
        elif combo_type == rules.THREE_PAIR_STRAIGHT:
            game_state.special_combo_message = "3 ĐÔI THÔNG!"
            game_state.special_combo_timer = pygame.time.get_ticks()
        elif combo_type == rules.FOUR_PAIR_STRAIGHT:
            game_state.special_combo_message = "4 ĐÔI THÔNG!"
            game_state.special_combo_timer = pygame.time.get_ticks()
        # Có thể thêm các loại bộ khác nếu muốn

    # Vẽ nút bấm (Khi đến lượt người chơi)
    # Cập nhật: Luôn hiển thị nút nếu có khả năng chặt tự do (jump-in)
    is_jump_in_possible = False
    if game_state.selected_cards:
        sel_info = rules.get_combination_info(game_state.selected_cards)
        if sel_info[0] in [rules.FOUR_PAIR_STRAIGHT, rules.FIVE_PAIR_STRAIGHT]:
            cp = game_state.played_cards if game_state.last_player_index != -1 else []
            if cp and rules.compare_combinations(sel_info, rules.get_combination_info(cp)):
                is_jump_in_possible = True

    if (game_state.current_turn == 0 or is_jump_in_possible) and not card_anim.active:
        # Kiểm tra xem bộ bài đang chọn có hợp lệ để đánh không
        # Đồng bộ logic: Nếu là người dẫn đầu vòng mới, có thể đánh bất kỳ bộ nào
        is_leader = game_state.last_player_index == -1
        current_played = game_state.played_cards if not is_leader else []
        
        can_play = rules.is_valid_move(game_state.selected_cards, current_played, game_state.is_first_move and game_state.is_first_game)
        
        # Chỉ hiển thị đồng hồ nếu đúng lượt của mình
        if game_state.current_turn == 0:
            elapsed = pygame.time.get_ticks() - game_state.bot_timer
            remaining = max(0, (settings.PLAYER_TURN_LIMIT - elapsed) // 1000)
            timer_color = settings.TIMER_RED if remaining <= 5 else settings.WHITE
            ui.draw_message(screen, f"Thời gian: {remaining}s", font, timer_color, 
                            (WIDTH // 2, 420))
        
        # Nút ĐÁNH: Đổi màu dựa trên việc có đánh được hay không
        play_button.draw(screen, is_enabled=can_play)
        skip_button.draw(screen)

    # Vẽ bài người chơi (Dưới)
    player_hand = game_state.player_hands[0]
    start_x = (WIDTH - len(player_hand) * 40) // 2

    # Kiểm tra xem có lá bài nào đang được chọn không để áp dụng hiệu ứng mờ
    has_selection = len(game_state.selected_cards) > 0

    for i, card in enumerate(player_hand):
        x = start_x + i * 40
        is_selected = card in game_state.selected_cards
        y = 520 if is_selected else 560
        
        # Hiệu ứng Hover: Nếu chuột đang ở trên lá bài, cho nó nhích lên thêm
        temp_rect = pygame.Rect(x, y, 70, 100)
        if temp_rect.collidepoint(mouse_pos) and not game_state.game_over and not card_anim.active:
            y -= 15

        draw_x, draw_y = x, y
        curr_size = settings.CARD_SIZE

        if card.id in card_images:
            img = card_images[card.id]
            
            # Hiệu ứng làm mờ và tối các lá bài không được chọn khi đang có lựa chọn khác
            if has_selection and not is_selected:
                # Bước 1: Blur bằng cách thu nhỏ rồi phóng to lại
                blur_surf = pygame.transform.smoothscale(img, (settings.CARD_SIZE[0]//5, settings.CARD_SIZE[1]//5))
                img = pygame.transform.smoothscale(blur_surf, settings.CARD_SIZE)
                # Bước 2: Dim (Làm tối) lá bài
                img.fill((150, 150, 150), special_flags=pygame.BLEND_RGB_MULT)
            
            # Hiệu ứng phóng to lá bài đang được chọn (Scale 1.1x)
            elif is_selected:
                new_w = int(settings.CARD_SIZE[0] * 1.1)
                new_h = int(settings.CARD_SIZE[1] * 1.1)
                img = pygame.transform.smoothscale(img, (new_w, new_h))
                # Căn chỉnh lại vị trí để bài to ra đều hai bên và nhô cao lên
                draw_x = x - (new_w - settings.CARD_SIZE[0]) // 2
                draw_y = y - (new_h - settings.CARD_SIZE[1])
            
            # Hiệu ứng viền sáng phát quang (Glow) khi đến lượt người chơi
            if game_state.current_turn == 0 and not deal_anim.active and not game_state.game_over:
                glow_val = int(130 + 50 * ((math.sin(pygame.time.get_ticks() * 0.005) + 1) / 2))
                glow_color = (glow_val, glow_val, 80)
                for thickness in range(1, 3):
                    glow_rect = pygame.Rect(draw_x - thickness, draw_y - thickness, 
                                            img.get_width() + thickness*2, img.get_height() + thickness*2)
                    pygame.draw.rect(screen, glow_color, glow_rect, width=1, border_radius=5 + thickness)
            
            screen.blit(img, (draw_x, draw_y))
        else:
            # Fallback nếu không có ảnh (cũng áp dụng làm tối nhẹ)
            rect_color = (200, 200, 200) if has_selection and not is_selected else settings.WHITE
            
            if is_selected:
                new_w = int(settings.CARD_SIZE[0] * 1.1)
                new_h = int(settings.CARD_SIZE[1] * 1.1)
                curr_size = (new_w, new_h)
                draw_x = x - (new_w - settings.CARD_SIZE[0]) // 2
                draw_y = y - (new_h - settings.CARD_SIZE[1])

            # Hiệu ứng viền sáng phát quang (Glow) khi đến lượt người chơi (Fallback)
            if game_state.current_turn == 0 and not deal_anim.active and not game_state.game_over:
                glow_val = int(130 + 50 * ((math.sin(pygame.time.get_ticks() * 0.005) + 1) / 2))
                glow_color = (glow_val, glow_val, 80)
                for thickness in range(1, 3):
                    glow_rect = pygame.Rect(draw_x - thickness, draw_y - thickness, 
                                            curr_size[0] + thickness*2, curr_size[1] + thickness*2)
                    pygame.draw.rect(screen, glow_color, glow_rect, width=1, border_radius=5 + thickness)

            pygame.draw.rect(screen, rect_color, (draw_x, draw_y, *curr_size), border_radius=5) # Nền trắng của lá bài
            if card.value != '5': # Bỏ viền đen cho lá số 5
                pygame.draw.rect(screen, settings.BLACK, (draw_x, draw_y, *curr_size), 1, border_radius=5)
            text_color = (180, 0, 0) if card.is_red() else (0, 0, 0)
            # Tách số và chất để hiển thị rõ ràng số 5/6
            val_surf = card_font.render(card.value, True, text_color)
            screen.blit(val_surf, (draw_x + 5, draw_y + 2))
            suit_surf = font.render(card.suit, True, text_color)
            suit_rect = suit_surf.get_rect(center=(draw_x + curr_size[0]//2, draw_y + curr_size[1]//2))
            screen.blit(suit_surf, suit_rect)

    if game_state.game_over:
        if not prev_game_over:
            if game_state.winner_of_last_game == 0:
                play_sound('win')
                particle_system.emit(WIDTH//2, HEIGHT//2, count=100)
            else:
                play_sound('lose')
                
        winner_idx = game_state.winner_of_last_game
        winner_name = game_state.player_name if winner_idx == 0 else f"BOT {winner_idx}"
        
        thui_msg = ""
        for j, other_hand in enumerate(game_state.player_hands):
            if winner_idx != j:
                for c in other_hand:
                    if c.value == '2': thui_msg = " CÓ NGƯỜI THÚI HEO!"
        
        # Hiệu ứng phóng to/thu nhỏ (pulse) dựa trên thời gian
        pulse = 1.0 + 0.05 * math.sin(pygame.time.get_ticks() * 0.005)
        
        # Tạo màu cầu vồng cho cả chữ và viền dựa trên thời gian (HSVA)
        hue = (pygame.time.get_ticks() // 5) % 360
        rainbow_color = pygame.Color(0)
        rainbow_color.hsva = (hue, 100, 100, 100)

        win_message = f"{winner_name} ĐÃ THẮNG!{thui_msg}"
        win_text_surf = font.render(win_message, True, rainbow_color)
        
        # Scale bề mặt chữ theo hiệu ứng pulse
        w, h = win_text_surf.get_size()
        win_text_surf = pygame.transform.smoothscale(win_text_surf, (int(w * pulse), int(h * pulse)))

        # Căn giữa văn bản đã scale
        text_rect = win_text_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 150))

        # Định nghĩa padding và thuộc tính viền
        padding = 20
        border_thickness = 3
        border_radius = 15
        
        # Tạo hình chữ nhật nền cho thông báo
        bg_rect = text_rect.inflate(padding * 2, padding * 2) # Mở rộng rect để có padding
        
        # Vẽ nền mờ (semi-transparent background)
        s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA) # Tạo surface hỗ trợ alpha
        s.fill((0, 0, 0, 180)) # Đổ màu đen với độ trong suốt 180 (trên 255)
        screen.blit(s, bg_rect.topleft)

        # Vẽ viền xung quanh nền
        pygame.draw.rect(screen, rainbow_color, bg_rect, border_thickness, border_radius=border_radius)
        
        # Vẽ văn bản thắng cuộc lên trên nền (đã được scale)
        screen.blit(win_text_surf, text_rect)

        # --- Vẽ Bảng Xếp Hạng Tổng Điểm ---
        # Sắp xếp danh sách người chơi theo tổng điểm giảm dần
        ranked_scores = sorted(enumerate(game_state.total_scores), key=lambda x: x[1], reverse=True)
        
        # Vẽ nền mờ cho bảng điểm (tự động thay đổi chiều cao dựa trên số lượng người chơi)
        board_width = 360
        board_height = 80 + len(ranked_scores) * 35
        board_rect = pygame.Rect(WIDTH // 2 - board_width // 2, HEIGHT // 2 - 50, board_width, board_height)
        s_board = pygame.Surface((board_rect.width, board_rect.height), pygame.SRCALPHA)
        s_board.fill((0, 0, 0, 180)) 
        screen.blit(s_board, board_rect.topleft)
        pygame.draw.rect(screen, (255, 215, 0), board_rect, 2, border_radius=15) # Viền màu vàng Gold
        
        # Tiêu đề bảng xếp hạng
        ui.draw_text(screen, "🏆 BẢNG XẾP HẠNG 🏆", font, (255, 215, 0), (WIDTH // 2, board_rect.y + 20), center=True)
        
        # Vẽ gạch dưới tiêu đề
        pygame.draw.line(screen, (255, 215, 0), (board_rect.x + 40, board_rect.y + 45), (board_rect.right - 40, board_rect.y + 45), 2)
        
        # Cài đặt màu cho từng hạng (Vàng, Bạc, Đồng, Trắng)
        rank_colors = [(255, 215, 0), (192, 192, 192), (205, 127, 50), settings.WHITE]
        
        for i, (p_idx, score) in enumerate(ranked_scores):
            p_name = game_state.player_name if p_idx == 0 else f"BOT {p_idx}"
            row_y = board_rect.y + 65 + i * 35
            
            color = rank_colors[i] if i < len(rank_colors) else settings.WHITE
            
            # Highlight nền cho người chơi hiện tại (Bạn)
            if p_idx == 0:
                highlight = pygame.Surface((board_rect.width - 20, 30), pygame.SRCALPHA)
                highlight.fill((255, 255, 255, 30))
                screen.blit(highlight, (board_rect.x + 10, row_y - 12))
            
            # Text bên trái (Hạng + Tên)
            rank_text = f"#{i+1}  {p_name}"
            ui.draw_text(screen, rank_text, small_font, color, (board_rect.x + 30, row_y - 8))
            
            # Text bên phải (Điểm)
            score_text = f"{score} điểm"
            score_w = small_font.size(score_text)[0]
            ui.draw_text(screen, score_text, small_font, color, (board_rect.right - 30 - score_w, row_y - 8))
        
        # Vẽ nút "Chơi lại"
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2
        continue_button.color = tuple(min(255, int(c + (255 - c) * 0.4 * pulse)) for c in settings.GREEN)
        continue_button.rect.y = board_rect.bottom + 15
        continue_button.update(mouse_pos)
        continue_button.draw(screen)

    # Cập nhật và Vẽ Emote bay
    for em in active_emotes[:]:
        em.update()
        em.draw(screen)
        if not em.active:
            active_emotes.remove(em)

    # Vẽ Menu Emote nếu đang mở
    if emote_menu_target is not None:
        target_rect = avatar_rects.get(emote_menu_target)
        if target_rect:
            menu_x = target_rect.right + 5
            menu_y = target_rect.top
            # Vẽ nền mờ
            pygame.draw.rect(screen, (0, 0, 0, 150), (menu_x - 5, menu_y - 5, 60, 120), border_radius=10)
            pygame.draw.rect(screen, settings.GOLD, (menu_x - 5, menu_y - 5, 60, 120), 1, border_radius=10)
            
            # Vẽ Tomato
            if 'tomato' in emotes:
                screen.blit(emotes['tomato'], (menu_x, menu_y))
            # Vẽ Beer
            if 'beer' in emotes:
                screen.blit(emotes['beer'], (menu_x, menu_y + 60))

    # Cập nhật Particle System (Hiệu ứng pháo hoa)
    particle_system.update()
    particle_system.draw(screen)
    
    for ft in floating_texts[:]:
        ft.update()
        ft.draw(screen)
        if not ft.active:
            floating_texts.remove(ft)
            
    prev_game_over = game_state.game_over

    # --- Vẽ Hộp Thoại Xác Nhận Thoát ---
    if show_exit_confirmation:
        # Tạo lớp phủ mờ toàn màn hình tối hơn
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        # Vẽ khung hộp thoại
        dialog_width, dialog_height = 440, 220
        dialog_rect = pygame.Rect(WIDTH // 2 - dialog_width // 2, HEIGHT // 2 - dialog_height // 2, dialog_width, dialog_height)
        
        # Nền hộp thoại
        s_dialog = pygame.Surface((dialog_rect.width, dialog_rect.height), pygame.SRCALPHA)
        s_dialog.fill((25, 25, 25, 245))
        screen.blit(s_dialog, dialog_rect.topleft)
        
        # Viền vàng Gold kép
        pygame.draw.rect(screen, (255, 215, 0), dialog_rect, 2, border_radius=15)
        pygame.draw.rect(screen, (80, 80, 80), dialog_rect.inflate(-8, -8), 1, border_radius=12)

        # Vẽ Tiêu đề
        ui.draw_text(screen, "⚠️ XÁC NHẬN THOÁT", title_font, (255, 215, 0), (WIDTH // 2, dialog_rect.y + 35), center=True)
        pygame.draw.line(screen, (100, 100, 100), (dialog_rect.x + 30, dialog_rect.y + 70), (dialog_rect.right - 30, dialog_rect.y + 70), 1)

        # Vẽ nội dung câu hỏi
        ui.draw_text(screen, "Bạn có chắc chắn muốn rời khỏi bàn?", font, settings.WHITE, (WIDTH // 2, dialog_rect.y + 105), center=True)
        
        # Cập nhật màu gốc cho nút (bỏ hiệu ứng pulse làm bợt màu)
        confirm_yes_button.color = (46, 204, 113) # GREEN
        confirm_no_button.color = (231, 76, 60) # RED
        
        # Chỉnh lại vị trí nút cho cân đối
        confirm_yes_button.rect.x = WIDTH // 2 - 130
        confirm_yes_button.rect.y = dialog_rect.bottom - 75
        confirm_no_button.rect.x = WIDTH // 2 + 10
        confirm_no_button.rect.y = dialog_rect.bottom - 75
        
        confirm_yes_button.update(mouse_pos)
        confirm_no_button.update(mouse_pos)
        confirm_yes_button.draw(screen)
        confirm_no_button.draw(screen)

    pygame.display.flip()
    clock.tick(settings.FPS)

pygame.quit()

if "--from-lobby" not in sys.argv:
    import subprocess
    import os
    main_py_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")
    subprocess.Popen([sys.executable, main_py_path], cwd=os.path.dirname(main_py_path))
sys.exit()
