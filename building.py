import pygame
from config import *

class MainBuilding:
    def __init__(self):
        self.width = 300
        self.height = 400
        self.x = SCREEN_WIDTH - self.width - 50
        self.y = SCREEN_HEIGHT // 2 - self.height // 2
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.color = BUILDING_COLOR
        
    def draw(self, screen):
        # Draw building
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, (100, 70, 50), self.rect, 5)
        
        # Draw roof
        roof_points = [
            (self.x, self.y),
            (self.x + self.width // 2, self.y - 40),
            (self.x + self.width, self.y)
        ]
        pygame.draw.polygon(screen, (178, 34, 34), roof_points)
        pygame.draw.polygon(screen, (139, 0, 0), roof_points, 3)
        
        # Draw door
        door_rect = pygame.Rect(
            self.x + self.width // 2 - 40,
            self.y + self.height - 80,
            80, 80
        )
        pygame.draw.rect(screen, (101, 67, 33), door_rect)
        pygame.draw.rect(screen, (70, 40, 20), door_rect, 5)
        
        # Draw door handle
        pygame.draw.circle(screen, (255, 215, 0), 
                         (door_rect.right - 15, door_rect.centery), 8)
        
        # Draw windows
        for i in range(2):
            for j in range(3):
                window_x = self.x + 30 + i * (self.width - 80)
                window_y = self.y + 50 + j * 100
                window_rect = pygame.Rect(window_x, window_y, 40, 60)
                pygame.draw.rect(screen, (200, 230, 255), window_rect)
                pygame.draw.rect(screen, (100, 120, 150), window_rect, 3)
                
                # Window cross
                pygame.draw.line(screen, (100, 120, 150),
                               (window_x, window_y + 30),
                               (window_x + 40, window_y + 30), 2)
                pygame.draw.line(screen, (100, 120, 150),
                               (window_x + 20, window_y),
                               (window_x + 20, window_y + 60), 2)
        
        # Draw sign
        font = pygame.font.SysFont(None, 36)
        sign_text = font.render("CASINO", True, (255, 215, 0))
        screen.blit(sign_text, (self.x + self.width // 2 - sign_text.get_width() // 2, self.y - 80))