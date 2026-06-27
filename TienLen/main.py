import pygame
import random
import math
import deck
import rules
import ai
import ui
import animation
import settings
import game
import save

pygame.init()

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
# Tải ảnh nền chính của game (mau-background-dep-2.jpg)
try:
    background = pygame.image.load("assets/mau-background-dep-2.jpg").convert()
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
except (pygame.error, FileNotFoundError):
    print("Lỗi: Không tìm thấy file 'assets/mau-background-dep-2.jpg'. Sử dụng nền mặc định.")
    # Fallback nếu không tìm thấy ảnh
    background = pygame.Surface((WIDTH, HEIGHT)) # Tạo một Surface mới
    background.fill((0, 100, 0)) # Nền xanh lá cây đơn giản

# Tải ảnh nền màn hình bắt đầu (image.png)
try:
    start_background = pygame.image.load("assets/image.png").convert()
    start_background = pygame.transform.scale(start_background, (WIDTH, HEIGHT))
except (pygame.error, FileNotFoundError):
    print("Lỗi: Không tìm thấy file 'assets/image.png'. Sử dụng nền mặc định.")
    # Fallback nếu không tìm thấy ảnh, dùng nền xanh lá cây đơn giản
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
                card_images[v+s] = pygame.transform.scale(img, settings.CARD_SIZE)
            except (pygame.error, FileNotFoundError):
                pass
    
    # Tải ảnh mặt sau bài cho Bot
    try: #
        back_img = pygame.image.load("assets/cards/back_dark.png").convert_alpha()
        card_images['back'] = pygame.transform.scale(back_img, settings.CARD_SIZE)
        card_images['back_bot_top'] = pygame.transform.scale(back_img, settings.BOT_CARD_SIZE)
        card_images['back_bot_side'] = pygame.transform.rotate(card_images['back_bot_top'], 90)
    except (pygame.error, FileNotFoundError):
        pass

load_card_images()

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

# Trạng thái màn hình
SCREEN_START = 0
SCREEN_GAME = 1
current_screen = SCREEN_START

# Khởi động hiệu ứng chia bài ngay khi vào game
center_pos = (WIDTH // 2 - 35, HEIGHT // 2 - 50)
player_target_positions = [
    ((WIDTH - 13*40)//2, 560), (15, HEIGHT // 2), 
    (WIDTH // 2, 15), (WIDTH - 80, HEIGHT // 2)
]

play_button = ui.Button(40, 440, 150, 50, "ĐÁNH", settings.GREEN, font)
skip_button = ui.Button(1090, 440, 150, 50, "BỎ LƯỢT", settings.RED, font)
continue_button = ui.Button(WIDTH // 2 - 90, HEIGHT // 2 + 95, 180, 55, "CHƠI TIẾP", settings.GREEN, font)
start_button = ui.Button(WIDTH // 2 - 100, HEIGHT // 2 + 50, 220, 60, "BẮT ĐẦU", settings.GREEN, title_font)
exit_button = ui.Button(WIDTH - 190, 20, 170, 50, "THOÁT GAME", settings.RED, font)
confirm_yes_button = ui.Button(WIDTH // 2 - 110, HEIGHT // 2 + 20, 100, 50, "CÓ", settings.GREEN, font)
confirm_no_button = ui.Button(WIDTH // 2 + 10, HEIGHT // 2 + 20, 100, 50, "KHÔNG", settings.RED, font)
show_exit_confirmation = False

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

while running:
    mouse_pos = pygame.mouse.get_pos()

    # -----------------
    # Sự kiện
    # -----------------
    if current_screen == SCREEN_START:
        # Hiệu ứng phát sáng nhấp nháy cho nút BẮT ĐẦU
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2  # Dao động từ 0 đến 1
        # Làm màu GREEN sáng hơn dựa trên pulse (pha thêm màu trắng)
        start_button.color = tuple(min(255, int(c + (255 - c) * 0.4 * pulse)) for c in settings.GREEN)
        
        start_button.update(mouse_pos)
        exit_button.update(mouse_pos)
        # Vẽ ảnh nền lung linh của bạn
        screen.blit(start_background, (0, 0))
        
        # Vẽ tiêu đề
        ui.draw_text(screen, "TIẾN LÊN MIỀN NAM", title_font, settings.WHITE, (WIDTH // 2, 100), center=True)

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

        board_rect = pygame.Rect(50, 170, 350, 330)
        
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

        # Vẽ ô nhập tên
        ui.draw_text(screen, "NHẬP TÊN NGƯỜI CHƠI:", small_font, settings.WHITE, (input_rect.x, input_rect.y - 35))
        box_color = settings.WHITE if input_active else (200, 200, 200)
        pygame.draw.rect(screen, box_color, input_rect, border_radius=10)
        pygame.draw.rect(screen, settings.BLACK, input_rect, 2, border_radius=10)
        
        # Hiển thị kết hợp tên đã gõ xong + chữ đang gõ dở
        display_text = (input_name + composition) if (input_name + composition) else "Nhập tên..."
        text_color = settings.BLACK if (input_name + composition) else settings.GRAY
        txt_surf = font.render(display_text, True, text_color)
        screen.blit(txt_surf, (input_rect.x + 15, input_rect.y + 10))

        # Vẽ con trỏ nhấp nháy
        if input_active and cursor_visible:
            cursor_x = input_rect.x + 15 + txt_surf.get_width()
            pygame.draw.line(screen, settings.BLACK, (cursor_x, input_rect.y + 10),
                             (cursor_x, input_rect.y + input_rect.height - 10), 2)
        
        # Cập nhật trạng thái nhấp nháy của con trỏ
        if pygame.time.get_ticks() - cursor_blink_timer > 500: # Nhấp nháy mỗi 0.5 giây
            cursor_visible = not cursor_visible
            cursor_blink_timer = pygame.time.get_ticks()

        # Vẽ nút BẮT ĐẦU bên dưới tiêu đề
        start_button.rect.centerx = WIDTH // 2
        start_button.rect.y = input_rect.y + 80
        start_button.draw(screen)

        # Vẽ nút THOÁT trên sảnh chờ
        exit_button.rect.x = WIDTH - 190
        exit_button.rect.y = 20
        exit_button.draw(screen)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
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
                    deal_anim.start(center_pos, player_target_positions)

                if exit_button.handle_click(event.pos):
                    running = False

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
                    game_state.reset_game(is_first=True)
                    input_name = game_state.player_name # Đồng bộ lại tên khi quay về màn hình bắt đầu
                    show_exit_confirmation = False
                elif confirm_no_button.handle_click((mouse_x, mouse_y)):
                    show_exit_confirmation = False
                continue

            # Xử lý nút THOÁT (Quay lại màn hình bắt đầu)
            if exit_button.handle_click((mouse_x, mouse_y)):
                show_exit_confirmation = True
                continue

            # Xử lý nút "Chơi lại" khi game kết thúc
            if game_state.game_over:
                if continue_button.handle_click((mouse_x, mouse_y)):
                    game_state.reset_game(is_first=False) # Bắt đầu ván mới, không phải ván đầu tiên của phiên
                    game_state.game_over = False
                    game_state.special_combo_message = None
                    game_state.special_combo_timer = 0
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

    # Vẽ Tiêu đề, Thông báo và Điểm số bằng hàm draw_text mới để có hiệu ứng đẹp
    ui.draw_text(screen, "TIẾN LÊN MIỀN NAM", title_font, settings.WHITE, (20, 20))
    ui.draw_text(screen, game_state.game_message, small_font, settings.YELLOW, (20, 65))
    
    # Hiển thị tên người chơi
    ui.draw_text(screen, game_state.player_name, font, settings.WHITE, (20, 130))
    # Hiển thị điểm số hiện tại của người chơi
    ui.draw_text(screen, f"Điểm: {game_state.total_scores[0]}", small_font, settings.WHITE, (20, 100))

    # Vẽ nút THOÁT GAME ở góc trên bên phải
    exit_button.draw(screen)

    # Nếu đang chia bài, vẽ hiệu ứng và tạm dừng vẽ các lá bài trên tay
    if deal_anim.active:
        deal_anim.draw(screen, card_images.get('back', card_images.get('back_bot_top')))
        pygame.display.flip()
        clock.tick(settings.FPS)
        continue

    # Vẽ bài của 3 Bot (3 hướng)
    # Bot 2 (Đối diện - Trên)
    spacing_top = 25 if game_state.game_over else 20
    start_x2 = (WIDTH - len(game_state.player_hands[2]) * spacing_top) // 2
    for i in range(len(game_state.player_hands[2])):
        bx, by = start_x2 + i * spacing_top, 15
        if not game_state.game_over and 'back_bot_top' in card_images:
            screen.blit(card_images['back_bot_top'], (bx, by))
        elif game_state.game_over:
            card = game_state.player_hands[2][i]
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
        
        # Hiệu ứng viền sáng phát quang (Glow) khi đến lượt của Bot 2
        if game_state.current_turn == 2 and not deal_anim.active and not game_state.game_over:
            glow_val = int(180 + 75 * ((math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2))
            glow_color = (100, glow_val, glow_val) # Màu xanh lam nhấp nháy cho Bot
            for thickness in range(1, 3): # Viền mỏng hơn cho Bot
                glow_rect = pygame.Rect(bx - thickness, by - thickness, settings.BOT_CARD_SIZE[0] + thickness*2, settings.BOT_CARD_SIZE[1] + thickness*2)
                pygame.draw.rect(screen, glow_color, glow_rect, width=1, border_radius=5 + thickness)
    ui.draw_text(screen, "BOT 2", font, settings.WHITE, (WIDTH // 2, 55), center=True)
    ui.draw_text(screen, f"Bot 2: {len(game_state.player_hands[2])} lá", small_font, settings.WHITE, (WIDTH // 2, 85), center=True)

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
    ui.draw_text(screen, "BOT 1", font, settings.WHITE, (15, start_y1 - 60))
    ui.draw_text(screen, f"Bot 1: {len(game_state.player_hands[1])} lá", small_font, settings.WHITE, (15, start_y1 - 30))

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
    ui.draw_text(screen, "BOT 3", font, settings.WHITE, (WIDTH - 150, start_y3 - 60))
    ui.draw_text(screen, f"Bot 3: {len(game_state.player_hands[3])} lá", small_font, settings.WHITE, (WIDTH - 150, start_y3 - 30))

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
        combo_type, _ = rules.get_combination_info(game_state.played_cards)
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
                            (WIDTH // 2, 480))
        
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
        
        # Vẽ nền mờ cho bảng điểm (trong game)
        board_width, board_height = 300, 150
        board_rect = pygame.Rect(WIDTH // 2 - board_width // 2, HEIGHT // 2 - 70, board_width, board_height)
        s_board = pygame.Surface((board_rect.width, board_rect.height), pygame.SRCALPHA)
        s_board.fill((0, 0, 0, 120)) 
        screen.blit(s_board, board_rect.topleft)
        pygame.draw.rect(screen, settings.WHITE, board_rect, 1, border_radius=10)

        ui.draw_text(screen, "BẢNG XẾP HẠNG", small_font, settings.YELLOW, (WIDTH // 2, HEIGHT // 2 - 55), center=True)
        for i, (p_idx, score) in enumerate(ranked_scores):
            p_name = game_state.player_name if p_idx == 0 else f"BOT {p_idx}"
            p_color = settings.GREEN if p_idx == 0 else settings.WHITE
            row_text = f"Top {i+1}: {p_name} - {score} điểm"
            ui.draw_text(screen, row_text, small_font, p_color, (WIDTH // 2, HEIGHT // 2 - 25 + i * 25), center=True)
        
        # Vẽ nút "Chơi lại"
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2
        continue_button.color = tuple(min(255, int(c + (255 - c) * 0.4 * pulse)) for c in settings.GREEN)
        continue_button.update(mouse_pos)
        continue_button.draw(screen)

    # --- Vẽ Hộp Thoại Xác Nhận Thoát ---
    if show_exit_confirmation:
        # Tạo lớp phủ mờ toàn màn hình
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        # Vẽ khung hộp thoại
        dialog_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 - 100, 400, 200)
        pygame.draw.rect(screen, (40, 40, 40), dialog_rect, border_radius=15)
        pygame.draw.rect(screen, settings.WHITE, dialog_rect, 2, border_radius=15)

        # Vẽ nội dung câu hỏi
        ui.draw_text(screen, "Bạn có chắc muốn thoát game?", font, settings.WHITE, (WIDTH // 2, HEIGHT // 2 - 40), center=True)
        
        # Hiệu ứng nhấp nháy cho nút CÓ và KHÔNG
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2
        confirm_yes_button.color = tuple(min(255, int(c + (255 - c) * 0.4 * pulse)) for c in settings.GREEN)
        confirm_no_button.color = tuple(min(255, int(c + (255 - c) * 0.4 * pulse)) for c in settings.RED)
        
        confirm_yes_button.update(mouse_pos)
        confirm_no_button.update(mouse_pos)
        confirm_yes_button.draw(screen)
        confirm_no_button.draw(screen)

    pygame.display.flip()
    clock.tick(settings.FPS)

pygame.quit()