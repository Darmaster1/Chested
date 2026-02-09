import pygame
from config import *
from textures import Textures

class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        self.texture = Textures.create_player_texture(PLAYER_SIZE)
        self.speed = PLAYER_SPEED
        self.direction = 0  # Angle in degrees
    
    def update(self, keys):
        # ... existing update code ...
        # Add direction calculation
        dx, dy = 0, 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= self.speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += self.speed
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= self.speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += self.speed

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= self.speed
            self.direction = 270
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += self.speed
            self.direction = 90
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= self.speed
            self.direction = 180
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += self.speed
            self.direction = 0
        
        # Diagonal movement
        if dx != 0 and dy != 0:
            if self.direction == 270 and dx > 0:
                self.direction = 315
            elif self.direction == 270 and dx < 0:
                self.direction = 225
            elif self.direction == 90 and dx > 0:
                self.direction = 45
            elif self.direction == 90 and dx < 0:
                self.direction = 135
        
        # ... rest of update code ...
                
        # Keep player on screen
        self.rect.x = max(0, min(SCREEN_WIDTH - PLAYER_SIZE, self.rect.x + dx))
        self.rect.y = max(0, min(SCREEN_HEIGHT - PLAYER_SIZE, self.rect.y + dy))
        
    def draw(self, screen):
        # Draw texture
        screen.blit(self.texture, self.rect)
        
        # Draw direction indicator
        direction_vector = pygame.Vector2(1, 0).rotate(self.direction)
        end_pos = (self.rect.centerx + direction_vector.x * 25, 
                  self.rect.centery + direction_vector.y * 25)
        pygame.draw.line(screen, (255, 50, 50), self.rect.center, end_pos, 3)