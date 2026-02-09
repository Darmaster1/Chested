import pygame
import random
from config import *

class SlotMachine:
    def __init__(self):
        self.bet_amount = MIN_BET
        self.spinning = False
        self.spin_time = 0
        self.reels = [0, 0, 0]  # Store FINAL results
        self.spinning_reels = [0, 0, 0]  # For animation during spin
        self.symbols = ['7', 'BAR', 'CHERRY', 'BELL', 'LEMON', 'DIAMOND']
        self.symbol_colors = [
            (255, 50, 50),     # 7 - Red
            (255, 215, 0),     # BAR - Gold
            (255, 0, 0),       # CHERRY - Red
            (255, 165, 0),     # BELL - Orange
            (255, 255, 0),     # LEMON - Yellow
            (185, 242, 255)    # DIAMOND - Light Blue
        ]
        # Fixed payout multipliers (x bet amount)
        self.payouts = {
            '777': 100,        # 100x
            'DIAMONDDIAMONDDIAMOND': 40,  # 40x
            'BARBARBAR': 50,   # 50x
            'CHERRYCHERRYCHERRY': 25,  # 25x
            'BELLBELLBELL': 15,  # 15x
            'LEMONLEMONLEMON': 10   # 10x
        }
        self.message = ""
        self.message_timer = 0
        self.result_symbols = ['', '', '']
        self.spin_start_time = 0
        self.reel_offsets = [0, 0, 0]
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.bet_amount = min(self.bet_amount + 10, 1000)
            elif event.key == pygame.K_DOWN:
                self.bet_amount = max(MIN_BET, self.bet_amount - 10)
            elif event.key == pygame.K_SPACE and not self.spinning:
                self.spin()
    
    def spin(self):
        if self.bet_amount < MIN_BET:
            self.message = f"Minimum bet is ${MIN_BET}!"
            self.message_timer = 60
            return
        
        self.spinning = True
        self.spin_time = 0
        self.spin_start_time = pygame.time.get_ticks()
        self.message = ""
        
        # Generate FINAL results FIRST
        for i in range(3):
            self.reels[i] = random.randint(0, len(self.symbols) - 1)
            self.result_symbols[i] = self.symbols[self.reels[i]]
        
        # Initialize spinning reels for animation
        self.spinning_reels = [random.randint(0, len(self.symbols) - 1) for _ in range(3)]
        self.reel_offsets = [random.randint(0, 100) for _ in range(3)]
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        
        if self.spinning:
            self.spin_time += 1
            
            # Update spinning animation
            current_time = pygame.time.get_ticks()
            for i in range(3):
                # Fast spinning at start, slow down toward the end
                spin_speed = 20 * max(0, 1 - (self.spin_time / 60))
                self.reel_offsets[i] = (self.reel_offsets[i] + spin_speed) % 100
                
                # During spin, show random symbols
                if self.spin_time < 50:  # First part of spin
                    self.spinning_reels[i] = random.randint(0, len(self.symbols) - 1)
                else:  # Slow down and align to final result
                    # Calculate progress in slowing phase
                    slow_progress = (self.spin_time - 50) / 10
                    if slow_progress >= 1:
                        self.spinning_reels[i] = self.reels[i]
                    else:
                        # Blend between random and final
                        if random.random() > slow_progress:
                            self.spinning_reels[i] = random.randint(0, len(self.symbols) - 1)
                        else:
                            self.spinning_reels[i] = self.reels[i]
            
            if self.spin_time >= 60:
                self.spinning = False
                # Ensure final state
                self.spinning_reels = self.reels.copy()
                return self.calculate_payout()
        
        return None
    
    def calculate_payout(self):
        result = ''.join(self.result_symbols)
        payout = 0
        
        # Check for winning combinations
        if self.reels[0] == self.reels[1] == self.reels[2]:
            if result in self.payouts:
                payout = self.bet_amount * self.payouts[result]
                self.message = f"JACKPOT! {result} - Won ${payout}!"
                self.message_timer = 120
                return payout
        
        # Check for any 7 (not three of a kind)
        sevens_count = sum(1 for sym in self.result_symbols if sym == '7')
        if sevens_count == 1:
            payout = self.bet_amount * 2
            self.message = f"One 7! Won ${payout}!"
            self.message_timer = 120
            return payout
        elif sevens_count == 2:
            payout = self.bet_amount * 5
            self.message = f"Two 7s! Won ${payout}!"
            self.message_timer = 120
            return payout
        
        # Check for any DIAMOND (not three of a kind)
        diamonds_count = sum(1 for sym in self.result_symbols if sym == 'DIAMOND')
        if diamonds_count == 1:
            payout = self.bet_amount * 3
            self.message = f"One DIAMOND! Won ${payout}!"
            self.message_timer = 120
            return payout
        elif diamonds_count == 2:
            payout = self.bet_amount * 8
            self.message = f"Two DIAMONDS! Won ${payout}!"
            self.message_timer = 120
            return payout
        
        # No win
        self.message = f"No win. Lost ${self.bet_amount}"
        self.message_timer = 120
        return -self.bet_amount
    
    def draw_reel(self, screen, x, y, reel_index, spinning=False):
        reel_width, reel_height = 120, 400
        reel_rect = pygame.Rect(x, y, reel_width, reel_height)
        
        # Draw reel frame
        pygame.draw.rect(screen, (139, 69, 19), reel_rect)  # Brown frame
        pygame.draw.rect(screen, (101, 67, 33), reel_rect, 5)
        
        # Draw reel window
        window_rect = pygame.Rect(x + 5, y + 5, reel_width - 10, reel_height - 10)
        pygame.draw.rect(screen, (200, 200, 220), window_rect)
        
        if spinning and self.spinning:
            # Draw multiple symbols moving during spin
            offset = self.reel_offsets[reel_index]
            for i in range(-2, 3):
                sym_idx = (self.spinning_reels[reel_index] + i) % len(self.symbols)
                sym_y = y + reel_height // 2 + i * 100 - offset
                if sym_y > y and sym_y < y + reel_height:
                    self.draw_symbol(screen, x + reel_width // 2, sym_y,
                                   self.symbols[sym_idx], 
                                   self.symbol_colors[sym_idx])
            
            # Draw center line to show where it will stop
            center_y = y + reel_height // 2
            pygame.draw.line(screen, (255, 50, 50), 
                           (x + 10, center_y), (x + reel_width - 10, center_y), 3)
        else:
            # Draw final symbol
            self.draw_symbol(screen, x + reel_width // 2, y + reel_height // 2, 
                           self.symbols[self.reels[reel_index]], 
                           self.symbol_colors[self.reels[reel_index]])
            
            # Highlight winning symbol
            if not self.spinning:
                pygame.draw.rect(screen, (255, 255, 0), 
                               (x + 5, y + reel_height // 2 - 40, reel_width - 10, 80), 3)
    
    def draw_symbol(self, screen, x, y, symbol, color):
        font = pygame.font.SysFont(None, 48)
        text = font.render(symbol, True, color)
        text_rect = text.get_rect(center=(x, y))
        
        # Add shadow
        shadow = font.render(symbol, True, (0, 0, 0))
        screen.blit(shadow, (x - text_rect.width // 2 + 2, y - text_rect.height // 2 + 2))
        screen.blit(text, (x - text_rect.width // 2, y - text_rect.height // 2))
    
    def draw(self, screen):
        screen.fill((30, 30, 50))  # Dark blue background
        
        # Title
        font = pygame.font.SysFont(None, 48)
        title = font.render("SLOT MACHINE", True, (255, 215, 0))
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        # Bet amount
        bet_font = pygame.font.SysFont(None, 36)
        bet_text = bet_font.render(f"Bet: ${self.bet_amount}", True, (255, 255, 255))
        screen.blit(bet_text, (50, 100))
        
        # Draw reels
        reel_spacing = 50
        start_x = (SCREEN_WIDTH - (3 * 120 + 2 * reel_spacing)) // 2
        
        for i in range(3):
            self.draw_reel(screen, start_x + i * (120 + reel_spacing), 150, i, self.spinning)
        
        # Draw current symbols
        if not self.spinning:
            symbol_font = pygame.font.SysFont(None, 32)
            symbols_display = f"{self.result_symbols[0]} - {self.result_symbols[1]} - {self.result_symbols[2]}"
            symbols_text = symbol_font.render(f"Result: {symbols_display}", True, (255, 255, 255))
            screen.blit(symbols_text, (SCREEN_WIDTH // 2 - symbols_text.get_width() // 2, 600))
        
        # Draw message
        if self.message and self.message_timer > 0:
            msg_font = pygame.font.SysFont(None, 36)
            msg_color = (100, 255, 100) if "Won" in self.message else (255, 100, 100) if "Lost" in self.message else TEXT_COLOR
            msg_text = msg_font.render(self.message, True, msg_color)
            screen.blit(msg_text, (SCREEN_WIDTH // 2 - msg_text.get_width() // 2, 650))
        
        # Draw payout table
        payout_font = pygame.font.SysFont(None, 24)
        payouts_y = 300
        
        pygame.draw.rect(screen, (50, 50, 70), (50, payouts_y - 10, 500, 250))
        pygame.draw.rect(screen, (255, 215, 0), (50, payouts_y - 10, 500, 250), 2)
        
        payout_title = payout_font.render("PAYOUTS (x bet amount):", True, (255, 215, 0))
        screen.blit(payout_title, (60, payouts_y))
        
        y_offset = 30
        for combo, payout in self.payouts.items():
            payout_text = payout_font.render(f"{combo}: {payout}x", True, (255, 255, 255))
            screen.blit(payout_text, (60, payouts_y + y_offset))
            y_offset += 25
        
        # Additional payouts
        extra_payouts = [
            "Two 7s: 5x",
            "One 7: 2x",
            "Two DIAMONDS: 8x",
            "One DIAMOND: 3x"
        ]
        
        for payout in extra_payouts:
            payout_text = payout_font.render(payout, True, (200, 200, 255))
            screen.blit(payout_text, (60, payouts_y + y_offset))
            y_offset += 25
        
        # Draw lever
        lever_x, lever_y = SCREEN_WIDTH - 150, 300
        pygame.draw.rect(screen, (139, 69, 19), (lever_x, lever_y, 40, 120))
        pygame.draw.rect(screen, (101, 67, 33), (lever_x, lever_y, 40, 120), 3)
        
        # Draw lever handle (animated when spinning)
        handle_y = lever_y + 60 if self.spinning else lever_y + 20
        pygame.draw.circle(screen, (200, 0, 0), (lever_x + 20, handle_y), 20)
        pygame.draw.circle(screen, (150, 0, 0), (lever_x + 20, handle_y), 20, 3)
        
        # Controls
        controls = [
            "SPACE: Pull lever",
            "UP/DOWN: Change bet",
            "ESC: Exit game"
        ]
        
        for i, control in enumerate(controls):
            text = pygame.font.SysFont(None, 24).render(control, True, (255, 255, 255))
            screen.blit(text, (SCREEN_WIDTH - 250, 100 + i * 40))