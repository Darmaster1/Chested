import pygame
import random
import math
from config import *

class DiceGame:
    def __init__(self):
        self.bet_amount = MIN_BET
        self.bet_type = "high"  # "high", "low", "specific"
        self.bet_number = 7
        self.rolling = False
        self.dice_values = [1, 1]
        self.roll_time = 0
        self.message = ""
        self.message_timer = 0
        self.result = None
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.bet_amount = min(self.bet_amount + 10, 1000)
            elif event.key == pygame.K_DOWN:
                self.bet_amount = max(MIN_BET, self.bet_amount - 10)
            elif event.key == pygame.K_1:
                self.bet_type = "high"
                self.message = "Betting on HIGH (>7)"
                self.message_timer = 60
            elif event.key == pygame.K_2:
                self.bet_type = "low"
                self.message = "Betting on LOW (<7)"
                self.message_timer = 60
            elif event.key == pygame.K_3:
                self.bet_type = "specific"
                self.message = f"Betting on SPECIFIC: {self.bet_number}"
                self.message_timer = 60
            elif event.key in [pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, 
                             pygame.K_8, pygame.K_9, pygame.K_0]:
                # Set specific number
                try:
                    num = int(pygame.key.name(event.key))
                    if num >= 2 and num <= 12:
                        self.bet_type = "specific"
                        self.bet_number = num
                        self.message = f"Betting on SPECIFIC: {num}"
                        self.message_timer = 60
                except:
                    pass
            elif event.key == pygame.K_SPACE and not self.rolling:
                self.roll()
    
    def roll(self):
        if self.bet_amount < MIN_BET:
            self.message = f"Minimum bet is ${MIN_BET}!"
            self.message_timer = 60
            return
        
        self.rolling = True
        self.roll_time = 30
        self.result = None
        self.message = ""
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        
        if self.rolling:
            self.roll_time -= 1
            if self.roll_time <= 0:
                self.rolling = False
                self.dice_values = [random.randint(1, 6), random.randint(1, 6)]
                return self.calculate_payout()
        return None
    
    def calculate_payout(self):
        total = sum(self.dice_values)
        
        if self.bet_type == "high" and total > 7:
            self.message = f"WIN! Total {total} > 7! Won ${self.bet_amount}"
            self.message_timer = 120
            return self.bet_amount
        elif self.bet_type == "low" and total < 7:
            self.message = f"WIN! Total {total} < 7! Won ${self.bet_amount}"
            self.message_timer = 120
            return self.bet_amount
        elif self.bet_type == "specific" and total == self.bet_number:
            self.message = f"JACKPOT! Total {total} = {self.bet_number}! Won ${self.bet_amount * 5}"
            self.message_timer = 120
            return self.bet_amount * 5
        else:
            self.message = f"LOSE! Total was {total}. Lost ${self.bet_amount}"
            self.message_timer = 120
            return -self.bet_amount
    
    def draw_dice(self, screen, x, y, value, size=80):
        # Draw dice square
        dice_rect = pygame.Rect(x, y, size, size)
        pygame.draw.rect(screen, (255, 255, 255), dice_rect, border_radius=10)
        pygame.draw.rect(screen, (0, 0, 0), dice_rect, 3, border_radius=10)
        
        # Draw dots based on value
        dot_color = (0, 0, 0)
        dot_radius = size // 10
        
        # Positions for dots (3x3 grid)
        positions = {
            1: [(size // 2, size // 2)],
            2: [(size // 4, size // 4), (3*size // 4, 3*size // 4)],
            3: [(size // 4, size // 4), (size // 2, size // 2), (3*size // 4, 3*size // 4)],
            4: [(size // 4, size // 4), (3*size // 4, size // 4), 
                (size // 4, 3*size // 4), (3*size // 4, 3*size // 4)],
            5: [(size // 4, size // 4), (3*size // 4, size // 4), (size // 2, size // 2),
                (size // 4, 3*size // 4), (3*size // 4, 3*size // 4)],
            6: [(size // 4, size // 4), (size // 4, size // 2), (size // 4, 3*size // 4),
                (3*size // 4, size // 4), (3*size // 4, size // 2), (3*size // 4, 3*size // 4)]
        }
        
        if value in positions:
            for pos in positions[value]:
                pygame.draw.circle(screen, dot_color, (x + pos[0], y + pos[1]), dot_radius)
    
    def draw(self, screen):
        screen.fill((40, 44, 52))
        
        # Draw title
        font = pygame.font.SysFont(None, 48)
        title = font.render("DICE ROLL", True, (255, 215, 0))
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        # Draw dice
        dice_x = SCREEN_WIDTH // 2 - 100
        dice_y = SCREEN_HEIGHT // 3
        
        if self.rolling:
            # Animate dice during roll
            self.draw_dice(screen, dice_x, dice_y, random.randint(1, 6))
            self.draw_dice(screen, dice_x + 200, dice_y, random.randint(1, 6))
        else:
            self.draw_dice(screen, dice_x, dice_y, self.dice_values[0])
            self.draw_dice(screen, dice_x + 200, dice_y, self.dice_values[1])
        
        # Draw total
        total_font = pygame.font.SysFont(None, 36)
        total = sum(self.dice_values)
        total_text = total_font.render(f"Total: {total}", True, TEXT_COLOR)
        screen.blit(total_text, (SCREEN_WIDTH // 2 - total_text.get_width() // 2, dice_y + 120))
        
        # Draw betting interface
        bet_font = pygame.font.SysFont(None, 36)
        bet_text = bet_font.render(f"Bet: ${self.bet_amount}", True, TEXT_COLOR)
        screen.blit(bet_text, (50, SCREEN_HEIGHT - 150))
        
        # Draw bet options
        options = ["High (>7)", "Low (<7)", "Specific Number"]
        option_font = pygame.font.SysFont(None, 28)
        
        for i, option in enumerate(options):
            color = (100, 200, 100) if i == ["high", "low", "specific"].index(self.bet_type) else TEXT_COLOR
            text = option_font.render(option, True, color)
            screen.blit(text, (50, 200 + i * 40))
        
        # Draw message
        if self.message and self.message_timer > 0:
            msg_font = pygame.font.SysFont(None, 32)
            msg_color = (100, 255, 100) if "WIN" in self.message else (255, 100, 100) if "LOSE" in self.message else TEXT_COLOR
            msg_text = msg_font.render(self.message, True, msg_color)
            screen.blit(msg_text, (SCREEN_WIDTH // 2 - msg_text.get_width() // 2, SCREEN_HEIGHT - 100))
        
        # Draw controls
        controls = [
            "CONTROLS:",
            "1: Bet HIGH (>7)",
            "2: Bet LOW (<7)",
            "3: Bet SPECIFIC",
            "4-0: Set specific number (2-12)",
            "UP/DOWN: Change bet amount",
            "SPACE: Roll dice",
            "ESC: Exit game"
        ]
        
        for i, control in enumerate(controls):
            text = pygame.font.SysFont(None, 24).render(control, True, TEXT_COLOR)
            screen.blit(text, (SCREEN_WIDTH - 300, 100 + i * 30))