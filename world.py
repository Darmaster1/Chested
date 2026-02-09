import pygame
import random
from config import *
from textures import Textures

class World:
    def __init__(self):
        self.width = SCREEN_WIDTH // TILE_SIZE
        self.height = SCREEN_HEIGHT // TILE_SIZE
        self.tiles = []
        self.props = []
        self.textures = {}
        self.generate_textures()
        self.generate_world()
    
    def generate_textures(self):
        # Pre-generate textures
        self.textures["grass"] = Textures.create_grass_texture(TILE_SIZE)
        self.textures["water"] = Textures.create_water_texture(TILE_SIZE)
        self.textures["tree"] = Textures.create_tree_texture(TILE_SIZE)
        self.textures["bush"] = Textures.create_bush_texture(TILE_SIZE)
        self.textures["rock"] = Textures.create_rock_texture(TILE_SIZE)
        self.textures["house"] = Textures.create_house_texture(TILE_SIZE * 2, TILE_SIZE * 2)
    
    def generate_world(self):
        # ... existing generate_world code ...
        # Just update the draw method
        # Generate base terrain
        for y in range(self.height):
            row = []
            for x in range(self.width):
                # Create grass with some variation
                if random.random() < 0.7:
                    row.append("grass")
                else:
                    row.append("path")
            self.tiles.append(row)
        
        # Add water features
        for _ in range(3):
            center_x = random.randint(2, self.width - 3)
            center_y = random.randint(2, self.height - 3)
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if 0 <= center_x + dx < self.width and 0 <= center_y + dy < self.height:
                        if dx*dx + dy*dy <= 4:
                            self.tiles[center_y + dy][center_x + dx] = "water"
        
        # Generate props (houses, bushes, trees, rocks)
        prop_types = ["house", "bush", "tree", "rock", "house", "bush"]
        
        for _ in range(25):  # Number of props
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            prop_type = random.choice(prop_types)
            self.props.append({
                "type": prop_type,
                "x": x * TILE_SIZE,
                "y": y * TILE_SIZE,
                "width": TILE_SIZE * (2 if prop_type == "house" else 1),
                "height": TILE_SIZE * (2 if prop_type == "house" else 1)
            })
    
    def draw(self, screen):
        # Draw tiles with textures
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                
                if tile == "grass":
                    if "grass" in self.textures:
                        screen.blit(self.textures["grass"], (x * TILE_SIZE, y * TILE_SIZE))
                    else:
                        pygame.draw.rect(screen, GRASS_GREEN, rect)
                
                elif tile == "water":
                    if "water" in self.textures:
                        screen.blit(self.textures["water"], (x * TILE_SIZE, y * TILE_SIZE))
                    else:
                        pygame.draw.rect(screen, WATER_BLUE, rect)
                
                else:
                    pygame.draw.rect(screen, PATH_COLOR, rect)
        
        # Draw props with textures
        for prop in self.props:
            if prop["type"] in self.textures:
                texture = self.textures[prop["type"]]
                screen.blit(texture, (prop["x"], prop["y"]))
            else:
                # Fallback to colored shapes
                rect = pygame.Rect(prop["x"], prop["y"], prop["width"], prop["height"])
                if prop["type"] == "house":
                    pygame.draw.rect(screen, (139, 69, 19), rect)
                    pygame.draw.rect(screen, (100, 50, 10), rect, 3)
                elif prop["type"] == "tree":
                    pygame.draw.rect(screen, (101, 67, 33), 
                                   (prop["x"] + TILE_SIZE // 3, prop["y"] + TILE_SIZE // 2,
                                    TILE_SIZE // 3, TILE_SIZE // 2))
                    pygame.draw.circle(screen, (34, 139, 34), 
                                     (prop["x"] + TILE_SIZE // 2, prop["y"] + TILE_SIZE // 3), 
                                     TILE_SIZE // 2)
                elif prop["type"] == "bush":
                    pygame.draw.circle(screen, (76, 153, 0), 
                                     (prop["x"] + TILE_SIZE // 2, prop["y"] + TILE_SIZE // 2), 
                                     TILE_SIZE // 2)