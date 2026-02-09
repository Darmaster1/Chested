import pygame
import random
from config import *
from textures import Textures

class Chest:
    def __init__(self, x, y, tier=None):
        self.rect = pygame.Rect(x, y, 40, 30)
        self.tier = tier or random.choices(
            list(CHEST_TIERS.keys()), 
            weights=list(CHEST_BASE_WEIGHTS.values()), 
            k=1
        )[0]
        self.color = CHEST_TIERS[self.tier]["color"]
        self.texture = Textures.create_chest_texture(self.tier, 40)
        self.opened = False
        self.money = 0
    
    def open(self, tier=None):
        if tier:
            self.tier = tier
            self.color = CHEST_TIERS[tier]["color"]
            self.texture = Textures.create_chest_texture(tier, 40)
        
        min_money, max_money = CHEST_TIERS[self.tier]["money_range"]
        self.money = random.randint(min_money, max_money)
        self.opened = True
        return self.money
    
    def draw(self, screen):
        # Draw texture
        screen.blit(self.texture, self.rect)
        
        if self.opened:
            # Draw sparkle effect
            for i in range(5):
                angle = random.random() * 6.28
                radius = random.randint(20, 30)
                x = self.rect.centerx + int(radius * pygame.math.Vector2(1, 0).rotate(angle).x)
                y = self.rect.centery + int(radius * pygame.math.Vector2(1, 0).rotate(angle).y)
                pygame.draw.circle(screen, (255, 255, 255, 128), (x, y), 3)
class ChestManager:
    def __init__(self, world):
        self.world = world
        self.chests = []
        self.spawn_chests()
    
    def spawn_chests(self):
        self.chests = []
        for prop in self.world.props:
            # Spawn chests near props
            if random.random() < CHEST_SPAWN_RATE:
                offset_x = random.randint(-TILE_SIZE // 2, TILE_SIZE // 2)
                offset_y = random.randint(-TILE_SIZE // 2, TILE_SIZE // 2)
                x = prop["x"] + prop["width"] // 2 + offset_x
                y = prop["y"] + prop["height"] // 2 + offset_y
                
                # Ensure chest is on screen
                x = max(20, min(SCREEN_WIDTH - 60, x))
                y = max(20, min(SCREEN_HEIGHT - 50, y))
                
                self.chests.append(Chest(x, y))
        
        # Also spawn some chests randomly in the world
        for _ in range(5):
            x = random.randint(50, SCREEN_WIDTH - 100)
            y = random.randint(50, SCREEN_HEIGHT - 100)
            self.chests.append(Chest(x, y))
    
    def draw(self, screen):
        for chest in self.chests:
            chest.draw(screen)

