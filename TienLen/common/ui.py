import pygame
from common import settings

class Button:
    def __init__(self, x, y, width, height, text, color, font, border_radius=12):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.font = font
        self.border_radius = border_radius
        self.is_hovered = False
        self.base_rect = self.rect.copy()

    def update(self, mouse_pos):
        """Cập nhật trạng thái hover của nút."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, screen, is_enabled=True, is_pressed=False):
        """Vẽ nút bấm lên màn hình. Nếu is_enabled=False, nút sẽ có màu xám."""
        # Tính toán màu sắc và kích thước dựa trên trạng thái
        current_rect = self.rect.copy()
        color = self.color

        if not is_enabled:
            color = settings.GRAY
        elif self.is_hovered:
            # Làm sáng màu lên một chút khi hover
            color = tuple(min(255, c + 30) for c in self.color)
            # Phóng to nút 5%
            current_rect = self.rect.inflate(self.rect.width * 0.05, self.rect.height * 0.05)
        
        if is_pressed and is_enabled:
            # Co lại một chút khi nhấn
            current_rect = self.rect.inflate(-self.rect.width * 0.05, -self.rect.height * 0.05)

        # Vẽ bóng đổ cho khung nút
        shadow_rect = current_rect.move(3, 3)
        pygame.draw.rect(screen, (20, 20, 20), shadow_rect, border_radius=self.border_radius)
        
        # Vẽ thân nút chính
        pygame.draw.rect(screen, color, current_rect, border_radius=self.border_radius)
        
        # Vẽ bóng đổ cho chữ trong nút
        shadow_surf = self.font.render(self.text, True, (20, 20, 20))
        text_surf = self.font.render(self.text, True, settings.WHITE)
        
        # Căn chỉnh chữ theo rect hiện tại (đã scale)
        text_rect = text_surf.get_rect(center=current_rect.center)
        # Vẽ bóng lệch 1 chút
        screen.blit(shadow_surf, (text_rect.x + 2, text_rect.y + 2))
        screen.blit(text_surf, text_rect)

    def handle_click(self, pos):
        """Kiểm tra xem tọa độ pos có nằm trong nút hay không."""
        return self.rect.collidepoint(pos)

def draw_text(screen, text, font, color, pos, center=False, shadow=True):
    """Hàm vẽ chữ có đổ bóng để đẹp và rõ hơn."""
    if shadow:
        shadow_surf = font.render(text, True, (30, 30, 30))
        s_rect = shadow_surf.get_rect(center=pos) if center else shadow_surf.get_rect(topleft=(pos[0]+2, pos[1]+2))
        if center: s_rect.center = (pos[0]+2, pos[1]+2)
        screen.blit(shadow_surf, s_rect)

    surf = font.render(text, True, color)
    rect = surf.get_rect(center=pos) if center else surf.get_rect(topleft=pos)
    screen.blit(surf, rect)

def draw_message(screen, text, font, color, center_pos):
    """Bọc lại hàm draw_text để giữ tương thích với code cũ."""
    draw_text(screen, text, font, color, center_pos, center=True)
