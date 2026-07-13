import pygame
import sys
import subprocess
import os
import math

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hoàng Gia Casino - Cổng Game Bài")

VIETNAMESE_FONTS = "segoeui,arial,tahoma,verdana"
title_font = pygame.font.SysFont(VIETNAMESE_FONTS, 64, bold=True)
subtitle_font = pygame.font.SysFont(VIETNAMESE_FONTS, 32, bold=True)
button_font = pygame.font.SysFont(VIETNAMESE_FONTS, 36, bold=True)
small_font = pygame.font.SysFont(VIETNAMESE_FONTS, 20, bold=False)

# Load assets
try:
    bg_img = pygame.image.load("assets/lobby_bg.png").convert()
    bg_img = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))
except:
    bg_img = pygame.Surface((WIDTH, HEIGHT))
    bg_img.fill((30, 30, 30))

try:
    logo_img = pygame.image.load("assets/casino_logo.png").convert_alpha()
    # Scale down logo to fit nicely
    lw, lh = logo_img.get_size()
    scale_factor = min(600 / lw, 200 / lh)
    logo_img = pygame.transform.smoothscale(logo_img, (int(lw * scale_factor), int(lh * scale_factor)))
except:
    logo_img = None

try:
    pygame.mixer.music.load("assets/sounds/lobby_bgm.wav")
    pygame.mixer.music.play(-1)
except:
    pass

try:
    click_sound = pygame.mixer.Sound("assets/sounds/play.wav")
    click_sound.set_volume(0.5)
except:
    click_sound = None

class Button:
    def __init__(self, x, y, w, h, text, subtext, color, text_color, is_disabled=False, font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.subtext = subtext
        self.color = color
        self.text_color = text_color
        self.is_disabled = is_disabled
        self.hovered = False
        self.scale = 1.0
        self.font = font if font else button_font

    def draw(self, surface):
        # Hover animation
        target_scale = 1.05 if self.hovered and not self.is_disabled else 1.0
        self.scale += (target_scale - self.scale) * 0.2
        
        cw, ch = int(self.rect.width * self.scale), int(self.rect.height * self.scale)
        cx = self.rect.centerx - cw // 2
        cy = self.rect.centery - ch // 2
        current_rect = pygame.Rect(cx, cy, cw, ch)

        # Shadow
        shadow_rect = current_rect.copy()
        shadow_rect.y += 5
        pygame.draw.rect(surface, (0, 0, 0, 150), shadow_rect, border_radius=20)

        # Main Button
        if self.is_disabled:
            draw_color = (100, 100, 100)
            border_color = (150, 150, 150)
        else:
            draw_color = (min(self.color[0]+30, 255), min(self.color[1]+30, 255), min(self.color[2]+30, 255)) if self.hovered else self.color
            border_color = (255, 215, 0) # Gold
            
        pygame.draw.rect(surface, draw_color, current_rect, border_radius=20)
        pygame.draw.rect(surface, border_color, current_rect, 4, border_radius=20)
        
        # Text
        txt_surf = self.font.render(self.text, True, self.text_color)
        txt_rect = txt_surf.get_rect(center=(current_rect.centerx, current_rect.centery - (15 if self.subtext else 0)))
        surface.blit(txt_surf, txt_rect)
        
        # Subtext
        if self.subtext:
            sub_surf = small_font.render(self.subtext, True, (220, 220, 220))
            sub_rect = sub_surf.get_rect(center=(current_rect.centerx, current_rect.centery + 20))
            surface.blit(sub_surf, sub_rect)

    def update(self, pos):
        if not self.is_disabled:
            self.hovered = self.rect.collidepoint(pos)

    def handle_click(self, pos):
        if not self.is_disabled and self.hovered:
            if click_sound: click_sound.play()
            return True
        return False

def draw_text_shadow(surface, text, font, color, x, y):
    shadow = font.render(text, True, (0, 0, 0))
    surface.blit(shadow, (x+3, y+3))
    text_surf = font.render(text, True, color)
    surface.blit(text_surf, (x, y))
    return text_surf.get_width()

def main():
    global screen, title_font, button_font, small_font, subtitle_font
    
    # 2 Nút bấm (Tách riêng subtext để không bị tràn chữ)
    btn_tienlen = Button(WIDTH//2 - 400, HEIGHT//2, 350, 120, "TIẾN LÊN MIỀN NAM", "Truyền thống", (46, 204, 113), (255,255,255))
    btn_xidach = Button(WIDTH//2 + 50, HEIGHT//2, 350, 120, "XÌ DÁCH", "Đỉnh Cao Đỏ Đen", (231, 76, 60), (255,255,255), is_disabled=False)
    btn_exit = Button(WIDTH - 150, 30, 120, 45, "X THOÁT", "", (180, 50, 50), (255, 255, 255), font=small_font)

    clock = pygame.time.Clock()
    running = True

    # Tạo hạt lấp lánh (Particle system)
    particles = []

    while running:
        mouse_pos = pygame.mouse.get_pos()
        btn_tienlen.update(mouse_pos)
        btn_xidach.update(mouse_pos)
        btn_exit.update(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_exit.handle_click(event.pos):
                    running = False
                elif btn_tienlen.handle_click(event.pos):
                    pygame.quit()
                    # Chạy Tiến Lên
                    subprocess.call([sys.executable, os.path.join("tienlen", "main_tienlen.py"), "--from-lobby"])
                    
                    # Khôi phục lại Game Hub sau khi chơi xong
                    pygame.init()
                    pygame.mixer.init()
                    screen = pygame.display.set_mode((WIDTH, HEIGHT))
                    pygame.display.set_caption("Hoàng Gia Casino - Cổng Game Bài")
                    title_font = pygame.font.SysFont(VIETNAMESE_FONTS, 64, bold=True)
                    subtitle_font = pygame.font.SysFont(VIETNAMESE_FONTS, 32, bold=True)
                    button_font = pygame.font.SysFont(VIETNAMESE_FONTS, 36, bold=True)
                    small_font = pygame.font.SysFont(VIETNAMESE_FONTS, 20, bold=False)
                    try:
                        pygame.mixer.music.load("assets/sounds/lobby_bgm.wav")
                        pygame.mixer.music.play(-1)
                    except: pass
                    
                elif btn_xidach.handle_click(event.pos):
                    pygame.quit()
                    subprocess.call([sys.executable, os.path.join("xidach", "main_xidach.py"), "--from-lobby"])
                    pygame.init()
                    pygame.mixer.init()
                    screen = pygame.display.set_mode((WIDTH, HEIGHT))
                    pygame.display.set_caption("Hoàng Gia Casino - Cổng Game Bài")
                    title_font = pygame.font.SysFont(VIETNAMESE_FONTS, 64, bold=True)
                    subtitle_font = pygame.font.SysFont(VIETNAMESE_FONTS, 32, bold=True)
                    button_font = pygame.font.SysFont(VIETNAMESE_FONTS, 36, bold=True)
                    small_font = pygame.font.SysFont(VIETNAMESE_FONTS, 20, bold=False)
                    try:
                        pygame.mixer.music.load("assets/sounds/lobby_bgm.wav")
                        pygame.mixer.music.play(-1)
                    except: pass

        # Vẽ nền
        screen.blit(bg_img, (0, 0))
        
        # Vẽ Overlay tối để nổi bật chữ
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (0, 0))
        
        # Cập nhật và vẽ hạt lấp lánh
        if len(particles) < 30 and random.random() < 0.1:
            particles.append([random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(1, 3)])
        for p in particles:
            p[1] -= p[2]
            if p[1] < 0:
                p[1] = HEIGHT
                p[0] = random.randint(0, WIDTH)
            alpha = int(abs(math.sin(pygame.time.get_ticks() / 500.0 + p[0])) * 255)
            surf = pygame.Surface((4, 4), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 215, 0, alpha), (2, 2), 2)
            screen.blit(surf, (p[0], int(p[1])))
        
        # Tiêu đề với bóng
        if logo_img:
            screen.blit(logo_img, (WIDTH//2 - logo_img.get_width()//2, 50))
        else:
            title = "HOÀNG GIA CASINO"
            tw = title_font.render(title, True, (0,0,0)).get_width()
            draw_text_shadow(screen, title, title_font, (255, 215, 0), WIDTH//2 - tw//2, 100)
            
        sub = "CỔNG GAME BÀI SỐ 1 VIỆT NAM"
        sw = subtitle_font.render(sub, True, (0,0,0)).get_width()
        draw_text_shadow(screen, sub, subtitle_font, (255, 255, 255), WIDTH//2 - sw//2, 220 if logo_img else 180)

        btn_tienlen.draw(screen)
        btn_xidach.draw(screen)
        btn_exit.draw(screen)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    import random
    main()
    pygame.quit()
    sys.exit()
