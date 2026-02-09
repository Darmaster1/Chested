import pygame
import random
import math  # Fixed: Added missing import
from config import *

class CoinFlipGame:
    def __init__(self):
        self.bet_amount = MIN_BET
        self.bet_side = "heads"  # "heads" or "tails"
        self.coin_state = 0  # 0 = heads, 1 = tails, 2 = flipping
        self.flip_angle = 0
        self.flip_speed = 0
        self.flip_duration = 0
        self.max_flip_duration = 90
        self.message = ""
        self.message_timer = 0
        self.result = None
        self.coin_rotation = 0
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.bet_amount = min(self.bet_amount + 10, 1000)
            elif event.key == pygame.K_DOWN:
                self.bet_amount = max(MIN_BET, self.bet_amount - 10)
            elif event.key == pygame.K_h:
                self.bet_side = "heads"
                self.message = "Betting on HEADS"
                self.message_timer = 60
            elif event.key == pygame.K_t:
                self.bet_side = "tails"
                self.message = "Betting on TAILS"
                self.message_timer = 60
            elif event.key == pygame.K_SPACE and self.coin_state != 2:
                self.flip_coin()
            elif event.key == pygame.K_r:
                self.reset_game()
    
    def flip_coin(self):
        if self.bet_amount < MIN_BET:
            self.message = f"Minimum bet is ${MIN_BET}!"
            self.message_timer = 60
            return
        
        self.coin_state = 2  # Flipping
        self.flip_speed = 30
        self.flip_angle = 0
        self.flip_duration = 0
        self.result = None
        self.message = ""
    
    def reset_game(self):
        self.coin_state = 0
        self.flip_angle = 0
        self.flip_speed = 0
        self.message = ""
        self.result = None
        self.message_timer = 0
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        
        if self.coin_state == 2:  # Flipping
            self.flip_duration += 1
            progress = min(self.flip_duration / self.max_flip_duration, 1)
            
            # Update coin rotation
            self.coin_rotation = (self.coin_rotation + 30) % 360
            
            # Slow down flip speed
            self.flip_speed = 30 * (1 - progress)
            
            if self.flip_duration >= self.max_flip_duration:
                # Land the coin
                self.coin_state = random.randint(0, 1)  # 0 = heads, 1 = tails
                self.result = "heads" if self.coin_state == 0 else "tails"
                
                # Calculate payout
                if self.result == self.bet_side:
                    self.message = f"WIN! {self.result.upper()}! Won ${self.bet_amount}!"
                    self.message_timer = 120
                    return self.bet_amount
                else:
                    self.message = f"LOSE! Coin landed on {self.result.upper()}. Lost ${self.bet_amount}!"
                    self.message_timer = 120
                    return -self.bet_amount
        
        return None
    
    def draw_coin(self, screen, x, y, size):
        # Draw coin with 3D effect
        if self.coin_state == 2:  # Flipping
            # Draw spinning coin with perspective
            ellipse_height = max(10, int(size * abs(pygame.math.Vector2(1, 0).rotate(self.coin_rotation).y)))
            coin_rect = pygame.Rect(x - size // 2, y - ellipse_height // 2, size, ellipse_height)
            
            # Draw edge
            pygame.draw.ellipse(screen, (200, 200, 200), coin_rect)
            pygame.draw.ellipse(screen, (150, 150, 150), coin_rect, 3)
            
            # Draw spinning effect lines
            for angle in range(0, 360, 45):
                rad = math.radians(angle + self.coin_rotation)
                start_x = x + math.cos(rad) * size * 0.3
                start_y = y + math.sin(rad) * ellipse_height * 0.3
                end_x = x + math.cos(rad) * size * 0.4
                end_y = y + math.sin(rad) * ellipse_height * 0.4
                pygame.draw.line(screen, (100, 100, 100), (start_x, start_y), (end_x, end_y), 2)
        else:
            # Draw flat coin
            pygame.draw.circle(screen, (255, 215, 0), (x, y), size // 2)  # Gold coin
            pygame.draw.circle(screen, (200, 170, 0), (x, y), size // 2, 5)  # Border
            
            # Draw heads or tails
            font = pygame.font.SysFont(None, 48)
            if self.coin_state == 0:  # Heads
                text = font.render("H", True, (0, 0, 0))
                # Draw king's face
                pygame.draw.circle(screen, (200, 150, 100), (x, y), size // 3)  # Face
                pygame.draw.circle(screen, (0, 0, 0), (x - 15, y - 10), 5)  # Left eye
                pygame.draw.circle(screen, (0, 0, 0), (x + 15, y - 10), 5)  # Right eye
                pygame.draw.arc(screen, (0, 0, 0), 
                              (x - 20, y - 5, 40, 30), 
                              math.pi * 0.8, math.pi * 2.2, 3)  # Smile
                pygame.draw.circle(screen, (200, 0, 0), (x, y - 25), 15)  # Crown jewel
            else:  # Tails
                text = font.render("T", True, (0, 0, 0))
                # Draw eagle/tail design
                pygame.draw.circle(screen, (180, 180, 180), (x, y), size // 3)
                # Draw wings
                for angle in [-45, 45]:
                    rad = math.radians(angle)
                    wing_x1 = x + math.cos(rad) * size * 0.4
                    wing_y1 = y + math.sin(rad) * size * 0.4
                    wing_x2 = x + math.cos(rad) * size * 0.2
                    wing_y2 = y + math.sin(rad) * size * 0.2
                    pygame.draw.line(screen, (150, 150, 150), (wing_x1, wing_y1), (wing_x2, wing_y2), 8)
            
            text_rect = text.get_rect(center=(x, y))
            screen.blit(text, text_rect)
    
    def draw(self, screen):
        screen.fill((40, 40, 60))  # Dark blue background
        
        # Title
        font = pygame.font.SysFont(None, 48)
        title = font.render("COIN FLIP", True, (255, 215, 0))
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        # Bet amount
        bet_font = pygame.font.SysFont(None, 36)
        bet_text = bet_font.render(f"Bet: ${self.bet_amount}", True, (255, 255, 255))
        screen.blit(bet_text, (50, 100))
        
        # Current bet side
        side_color = (100, 255, 100) if self.bet_side == "heads" else (255, 255, 255)
        side_text = bet_font.render(f"Betting on: {self.bet_side.upper()}", True, side_color)
        screen.blit(side_text, (50, 150))
        
        # Draw coin
        self.draw_coin(screen, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 150)
        
        # Draw result
        if self.result:
            result_font = pygame.font.SysFont(None, 36)
            result_color = (100, 255, 100) if self.result == self.bet_side else (255, 100, 100)
            result_text = result_font.render(f"Coin landed on: {self.result.upper()}", True, result_color)
            screen.blit(result_text, (SCREEN_WIDTH // 2 - result_text.get_width() // 2, 450))
        
        # Draw message
        if self.message and self.message_timer > 0:
            msg_font = pygame.font.SysFont(None, 32)
            msg_color = (100, 255, 100) if "WIN" in self.message else (255, 100, 100) if "LOSE" in self.message else TEXT_COLOR
            msg_text = msg_font.render(self.message, True, msg_color)
            screen.blit(msg_text, (SCREEN_WIDTH // 2 - msg_text.get_width() // 2, 500))
        
        # Draw betting buttons
        heads_rect = pygame.Rect(100, 550, 200, 60)
        tails_rect = pygame.Rect(350, 550, 200, 60)
        
        heads_color = (100, 200, 100) if self.bet_side == "heads" else (70, 70, 100)
        tails_color = (100, 200, 100) if self.bet_side == "tails" else (70, 70, 100)
        
        pygame.draw.rect(screen, heads_color, heads_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 215, 0), heads_rect, 3, border_radius=10)
        
        pygame.draw.rect(screen, tails_color, tails_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 215, 0), tails_rect, 3, border_radius=10)
        
        button_font = pygame.font.SysFont(None, 32)
        heads_text = button_font.render("HEADS (H)", True, (255, 255, 255))
        tails_text = button_font.render("TAILS (T)", True, (255, 255, 255))
        
        screen.blit(heads_text, (heads_rect.centerx - heads_text.get_width() // 2, 
                                heads_rect.centery - heads_text.get_height() // 2))
        screen.blit(tails_text, (tails_rect.centerx - tails_text.get_width() // 2, 
                                tails_rect.centery - tails_text.get_height() // 2))
        
        # Controls
        controls = [
            "CONTROLS:",
            "H: Bet Heads",
            "T: Bet Tails",
            "SPACE: Flip coin",
            "R: Reset game",
            "UP/DOWN: Change bet",
            "ESC: Exit game"
        ]
        
        for i, control in enumerate(controls):
            text = pygame.font.SysFont(None, 24).render(control, True, (255, 255, 255))
            screen.blit(text, (SCREEN_WIDTH - 250, 100 + i * 40))