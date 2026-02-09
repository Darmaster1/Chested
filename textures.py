import pygame
import random
import math
from config import *

class Textures:
    @staticmethod
    def create_player_texture(size):
        """Create a player character texture"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # Body (rounded rectangle)
        body_rect = pygame.Rect(5, 5, size - 10, size - 10)
        pygame.draw.rect(surface, (66, 135, 245), body_rect, border_radius=10)
        pygame.draw.rect(surface, (40, 100, 220), body_rect, 3, border_radius=10)
        
        # Face
        pygame.draw.circle(surface, (255, 220, 180), 
                          (size // 2, size // 3), size // 5)
        
        # Eyes
        eye_size = size // 15
        pygame.draw.circle(surface, (0, 0, 0), 
                          (size // 2 - size // 8, size // 3), eye_size)
        pygame.draw.circle(surface, (0, 0, 0), 
                          (size // 2 + size // 8, size // 3), eye_size)
        
        # Mouth
        pygame.draw.arc(surface, (0, 0, 0), 
                       (size // 2 - 15, size // 3 + 5, 30, 20), 
                       0, math.pi, 2)
        
        return surface
    
    @staticmethod
    def create_tree_texture(size):
        """Create a tree texture"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # Trunk
        trunk_width = size // 3
        trunk_height = size // 2
        trunk_rect = pygame.Rect(size // 2 - trunk_width // 2, 
                                size - trunk_height, 
                                trunk_width, trunk_height)
        pygame.draw.rect(surface, (101, 67, 33), trunk_rect)
        
        # Leaves (three overlapping circles)
        leaf_colors = [(34, 139, 34), (50, 150, 50), (70, 170, 70)]
        leaf_sizes = [size // 2, size // 2.2, size // 2.4]
        
        for i, (color, leaf_size) in enumerate(zip(leaf_colors, leaf_sizes)):
            y_offset = size // 4 - i * 5
            pygame.draw.circle(surface, color, 
                             (size // 2, y_offset), leaf_size)
        
        return surface
    
    @staticmethod
    def create_bush_texture(size):
        """Create a bush texture"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # Main bush shape
        pygame.draw.circle(surface, (76, 153, 0), 
                          (size // 2, size // 2), size // 2)
        
        # Add texture with smaller circles
        for _ in range(15):
            x = random.randint(size // 4, 3 * size // 4)
            y = random.randint(size // 4, 3 * size // 4)
            radius = random.randint(5, 15)
            color = (86, 173, 0) if random.random() > 0.5 else (66, 133, 0)
            pygame.draw.circle(surface, color, (x, y), radius)
        
        # Berries
        for _ in range(8):
            x = random.randint(size // 4, 3 * size // 4)
            y = random.randint(size // 4, 3 * size // 4)
            pygame.draw.circle(surface, (255, 50, 50), (x, y), 4)
            pygame.draw.circle(surface, (200, 0, 0), (x, y), 4, 1)
        
        return surface
    
    @staticmethod
    def create_rock_texture(size):
        """Create a rock texture"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # Irregular rock shape using multiple circles
        centers = [
            (size // 2, size // 2),
            (size // 3, size // 3),
            (2 * size // 3, size // 3),
            (size // 3, 2 * size // 3),
            (2 * size // 3, 2 * size // 3)
        ]
        
        for center in centers:
            radius = random.randint(size // 4, size // 3)
            # Vary the gray color slightly
            gray_value = random.randint(100, 140)
            color = (gray_value, gray_value, gray_value)
            pygame.draw.circle(surface, color, center, radius)
        
        # Add cracks
        for _ in range(3):
            start_x = random.randint(size // 4, 3 * size // 4)
            start_y = random.randint(size // 4, 3 * size // 4)
            end_x = start_x + random.randint(-20, 20)
            end_y = start_y + random.randint(-20, 20)
            pygame.draw.line(surface, (70, 70, 70), 
                           (start_x, start_y), (end_x, end_y), 2)
        
        return surface
    
    @staticmethod
    def create_house_texture(width, height):
        """Create a house texture"""
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # House body
        house_rect = pygame.Rect(0, height // 3, width, 2 * height // 3)
        pygame.draw.rect(surface, (139, 69, 19), house_rect)
        pygame.draw.rect(surface, (100, 50, 10), house_rect, 3)
        
        # Roof
        roof_points = [
            (0, height // 3),
            (width // 2, 0),
            (width, height // 3)
        ]
        pygame.draw.polygon(surface, (178, 34, 34), roof_points)
        pygame.draw.polygon(surface, (139, 0, 0), roof_points, 3)
        
        # Door
        door_width = width // 4
        door_height = height // 3
        door_rect = pygame.Rect(width // 2 - door_width // 2, 
                               2 * height // 3, 
                               door_width, door_height)
        pygame.draw.rect(surface, (101, 67, 33), door_rect)
        pygame.draw.rect(surface, (70, 40, 20), door_rect, 3)
        
        # Door handle
        pygame.draw.circle(surface, (255, 215, 0), 
                          (door_rect.right - 10, door_rect.centery), 5)
        
        # Windows
        window_size = width // 6
        for i in range(2):
            for j in range(2):
                window_x = width // 4 + i * width // 2
                window_y = height // 3 + 20 + j * (door_height - 20)
                window_rect = pygame.Rect(window_x - window_size // 2, 
                                         window_y - window_size // 2,
                                         window_size, window_size)
                pygame.draw.rect(surface, (200, 230, 255), window_rect)
                pygame.draw.rect(surface, (100, 120, 150), window_rect, 2)
                
                # Window panes
                pygame.draw.line(surface, (100, 120, 150),
                               (window_x - window_size // 2, window_y),
                               (window_x + window_size // 2, window_y), 2)
                pygame.draw.line(surface, (100, 120, 150),
                               (window_x, window_y - window_size // 2),
                               (window_x, window_y + window_size // 2), 2)
        
        return surface
    
    @staticmethod
    def create_chest_texture(tier, size=40):
        """Create a chest texture for a specific tier"""
        surface = pygame.Surface((size, int(size * 0.75)), pygame.SRCALPHA)
        
        # Get tier color
        tier_color = CHEST_TIERS[tier]["color"]
        
        # Chest body
        body_rect = pygame.Rect(0, size // 3, size, size // 2)
        pygame.draw.rect(surface, tier_color, body_rect, border_radius=5)
        
        # Darker border color
        border_color = (
            max(0, tier_color[0] - 40),
            max(0, tier_color[1] - 40),
            max(0, tier_color[2] - 40)
        )
        pygame.draw.rect(surface, border_color, body_rect, 2, border_radius=5)
        
        # Chest lid
        lid_points = [
            (0, size // 3),
            (size, size // 3),
            (size - 10, size // 6),
            (10, size // 6)
        ]
        
        # Lid color (lighter than body)
        lid_color = (
            min(255, tier_color[0] + 20),
            min(255, tier_color[1] + 20),
            min(255, tier_color[2] + 20)
        )
        pygame.draw.polygon(surface, lid_color, lid_points)
        
        # Lid border
        lid_border_color = (
            max(0, lid_color[0] - 20),
            max(0, lid_color[1] - 20),
            max(0, lid_color[2] - 20)
        )
        pygame.draw.polygon(surface, lid_border_color, lid_points, 2)
        
        # Chest bands
        band_color = (
            max(0, tier_color[0] - 50),
            max(0, tier_color[1] - 50),
            max(0, tier_color[2] - 50)
        )
        for i in range(1, 3):
            band_x = i * size // 3
            pygame.draw.line(surface, band_color, 
                           (band_x, size // 3), (band_x, 2 * size // 3), 3)
        
        # Lock
        lock_center = (size // 2, size // 3 + 5)
        pygame.draw.circle(surface, (255, 215, 0), lock_center, 6)
        pygame.draw.circle(surface, (200, 170, 0), lock_center, 6, 1)
        
        # Lock details
        pygame.draw.circle(surface, (150, 120, 0), lock_center, 3)
        
        # Add shine effect
        pygame.draw.circle(surface, (255, 255, 255, 100), 
                          (size // 4, size // 4), 5)
        
        return surface
    
    @staticmethod
    def create_water_texture(tile_size):
        """Create an animated water texture"""
        surface = pygame.Surface((tile_size, tile_size), pygame.SRCALPHA)
        
        # Base water color with gradient
        for y in range(tile_size):
            # Create gradient from light to dark blue
            blue_value = 150 + int(50 * math.sin(y / tile_size * math.pi))
            color = (30, 100, blue_value, 200)
            pygame.draw.line(surface, color, (0, y), (tile_size, y))
        
        # Wave patterns
        wave_color = (60, 140, 220, 150)
        for i in range(3):
            wave_y = tile_size // 3 * (i + 1)
            for x in range(0, tile_size, 10):
                # Use a fixed value for static texture
                wave_height = 3 * math.sin(x / 10)
                pygame.draw.arc(surface, wave_color, 
                              (x - 5, wave_y - 5 + wave_height, 10, 5), 
                              0, math.pi, 1)
        
        return surface
    
    @staticmethod
    def create_grass_texture(tile_size):
        """Create a grass texture with blades"""
        surface = pygame.Surface((tile_size, tile_size))
        
        # Base grass color
        base_color = GRASS_GREEN
        pygame.draw.rect(surface, base_color, (0, 0, tile_size, tile_size))
        
        # Add grass blades
        blade_color = (base_color[0] - 20, base_color[1] - 20, base_color[2] - 20)
        for _ in range(20):
            x = random.randint(0, tile_size)
            y = random.randint(0, tile_size)
            blade_height = random.randint(3, 8)
            blade_width = 1
            
            # Draw grass blade
            blade_points = [
                (x, y),
                (x + blade_width, y - blade_height),
                (x - blade_width, y - blade_height)
            ]
            pygame.draw.polygon(surface, blade_color, blade_points)
        
        # Add some flowers/color variation
        for _ in range(5):
            x = random.randint(0, tile_size)
            y = random.randint(0, tile_size)
            flower_color = random.choice([(255, 100, 100), (255, 200, 100), (100, 200, 255)])
            pygame.draw.circle(surface, flower_color, (x, y), 2)
        
        return surface
    
    @staticmethod
    def create_path_texture(tile_size):
        """Create a path/ground texture"""
        surface = pygame.Surface((tile_size, tile_size))
        
        # Base path color
        base_color = PATH_COLOR
        pygame.draw.rect(surface, base_color, (0, 0, tile_size, tile_size))
        
        # Add some variation
        for _ in range(10):
            x = random.randint(0, tile_size)
            y = random.randint(0, tile_size)
            radius = random.randint(2, 5)
            variation = random.randint(-10, 10)
            stone_color = (
                max(0, min(255, base_color[0] + variation)),
                max(0, min(255, base_color[1] + variation)),
                max(0, min(255, base_color[2] + variation))
            )
            pygame.draw.circle(surface, stone_color, (x, y), radius)
        
        return surface