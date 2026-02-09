import pygame
import random
import math
from config import *

class RouletteGame:
    def __init__(self):
        self.bet_amount = MIN_BET
        self.bet_type = "red"
        self.bet_number = 0
        self.spinning = False
        self.result = None
        self.wheel_position = 0
        self.spin_speed = 0
        self.numbers = list(range(37))
        self.red_numbers = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
        self.message = ""
        self.message_timer = 0
        
        # European roulette layout (actual wheel order)
        self.wheel_layout = [
            0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 
            33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26
        ]
        
        # Store colors for each number
        self.number_colors = {}
        for num in range(37):
            if num == 0:
                self.number_colors[num] = (0, 128, 0)  # Green
            elif num in self.red_numbers:
                self.number_colors[num] = (255, 0, 0)  # Red
            else:
                self.number_colors[num] = (0, 0, 0)  # Black
    
    def get_number_at_pointer(self):
        """Determine which number is currently at the pointer (top position)"""
        # The pointer is at 270 degrees (top) in pygame coordinates
        pointer_angle = 270
        
        # Normalize the wheel position to 0-360 range
        normalized_position = self.wheel_position % 360
        
        # Calculate angle per slot (there are 37 slots)
        angle_per_slot = 360 / 37
        
        # Find which slot contains the pointer angle
        # We need to account for the wheel rotation
        for i, number in enumerate(self.wheel_layout):
            # Calculate the angle for this slot (accounting for wheel rotation)
            slot_angle = (i * angle_per_slot - normalized_position) % 360
            next_slot_angle = ((i + 1) * angle_per_slot - normalized_position) % 360
            
            # Handle wrap-around at 0 degrees
            if slot_angle > next_slot_angle:
                # Slot wraps around 0 degrees
                if pointer_angle >= slot_angle or pointer_angle <= next_slot_angle:
                    return number
            else:
                # Normal case
                if slot_angle <= pointer_angle <= next_slot_angle:
                    return number
        
        # Fallback: return 0 if something went wrong
        return 0
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.bet_amount = min(self.bet_amount + 10, 1000)
            elif event.key == pygame.K_DOWN:
                self.bet_amount = max(MIN_BET, self.bet_amount - 10)
            elif event.key == pygame.K_1:
                self.bet_type = "red"
                self.message = "Betting on RED"
                self.message_timer = 60
            elif event.key == pygame.K_2:
                self.bet_type = "black"
                self.message = "Betting on BLACK"
                self.message_timer = 60
            elif event.key == pygame.K_3:
                self.bet_type = "green"
                self.message = "Betting on GREEN (0)"
                self.message_timer = 60
            elif event.key in [pygame.K_0, pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, 
                             pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9]:
                if event.key != pygame.K_0 or (event.key == pygame.K_0 and pygame.key.get_mods() & pygame.KMOD_SHIFT):
                    # Handle number input
                    try:
                        num = int(pygame.key.name(event.key))
                        if num >= 0 and num <= 36:
                            self.bet_type = "number"
                            self.bet_number = num
                            self.message = f"Betting on NUMBER {num}"
                            self.message_timer = 60
                    except:
                        pass
            elif event.key == pygame.K_SPACE and not self.spinning:
                self.spin()
    
    def spin(self):
        if self.bet_amount < MIN_BET:
            self.message = f"Minimum bet is ${MIN_BET}!"
            self.message_timer = 60
            return
        
        self.spinning = True
        self.result = None
        
        # Set random spin parameters
        self.spin_speed = random.uniform(25, 35)  # Random initial speed
        self.message = "Spinning..."
        self.message_timer = 30
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        
        if self.spinning:
            # Apply friction to slow down
            self.spin_speed *= 0.99
            self.wheel_position += self.spin_speed
            
            # When the wheel almost stops, determine the result
            if self.spin_speed < 0.2:
                self.spinning = False
                self.spin_speed = 0
                
                # Determine the result based on which number is at the pointer
                self.result = self.get_number_at_pointer()
                return self.calculate_payout()
        
        return None
    
    def calculate_payout(self):
        if self.bet_type == "number" and self.bet_number == self.result:
            self.message = f"WIN! Number {self.result} hit! Won ${self.bet_amount * 35}"
            self.message_timer = 120
            return self.bet_amount * 35
        elif self.bet_type == "red" and self.result in self.red_numbers:
            self.message = f"WIN! Red {self.result} hit! Won ${self.bet_amount}"
            self.message_timer = 120
            return self.bet_amount
        elif self.bet_type == "black" and self.result not in self.red_numbers and self.result != 0:
            self.message = f"WIN! Black {self.result} hit! Won ${self.bet_amount}"
            self.message_timer = 120
            return self.bet_amount
        elif self.bet_type == "green" and self.result == 0:
            self.message = f"JACKPOT! Green 0 hit! Won ${self.bet_amount * 35}"
            self.message_timer = 120
            return self.bet_amount * 35
        else:
            self.message = f"LOSE! Result was {self.result}. Lost ${self.bet_amount}"
            self.message_timer = 120
            return -self.bet_amount
    
    def draw(self, screen):
        screen.fill((40, 44, 52))
        
        # Draw title
        font = pygame.font.SysFont(None, 48)
        title = font.render("ROULETTE", True, (255, 215, 0))
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        # Draw bet amount
        bet_font = pygame.font.SysFont(None, 36)
        bet_text = bet_font.render(f"Bet Amount: ${self.bet_amount}", True, TEXT_COLOR)
        screen.blit(bet_text, (50, 100))
        
        # Draw current bet
        bet_type_text = bet_font.render(f"Current Bet: {self.bet_type}", True, TEXT_COLOR)
        screen.blit(bet_type_text, (50, 140))
        
        if self.bet_type == "number":
            bet_num_text = bet_font.render(f"Number: {self.bet_number}", True, TEXT_COLOR)
            screen.blit(bet_num_text, (50, 180))
        
        # Draw wheel
        center_x, center_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3
        radius = 200
        
        # Draw wheel segments
        angle_per_slot = 360 / 37
        
        for i, number in enumerate(self.wheel_layout):
            # Calculate angle for this slot (accounting for wheel rotation)
            angle = i * angle_per_slot - self.wheel_position
            start_angle = math.radians(angle)
            end_angle = math.radians(angle + angle_per_slot)
            
            # Get color for this number
            color = self.number_colors[number]
            
            # Draw segment
            points = [(center_x, center_y)]
            for a in [start_angle, end_angle]:
                x = center_x + radius * math.cos(a)
                y = center_y + radius * math.sin(a)
                points.append((x, y))
            
            pygame.draw.polygon(screen, color, points)
            pygame.draw.polygon(screen, (255, 255, 255), points, 1)
            
            # Draw number at the slot's position
            mid_angle = start_angle + (end_angle - start_angle) / 2
            text_x = center_x + (radius * 0.7) * math.cos(mid_angle)
            text_y = center_y + (radius * 0.7) * math.sin(mid_angle)
            
            num_font = pygame.font.SysFont(None, 20)
            text = num_font.render(str(number), True, (255, 255, 255))
            text_rect = text.get_rect(center=(text_x, text_y))
            
            # Rotate text to be readable
            text_rotation = -math.degrees(mid_angle) - 90
            rotated_text = pygame.transform.rotate(text, text_rotation)
            rotated_rect = rotated_text.get_rect(center=(text_x, text_y))
            screen.blit(rotated_text, rotated_rect)
        
        # Draw fixed pointer at the TOP
        pointer_y = center_y - radius - 10
        pygame.draw.polygon(screen, (255, 50, 50), [
            (center_x, pointer_y),
            (center_x - 15, pointer_y + 20),
            (center_x + 15, pointer_y + 20)
        ])
        
        # Highlight the number at the pointer when wheel stops
        if not self.spinning and self.result is not None:
            # Find the angle of the winning number
            for i, number in enumerate(self.wheel_layout):
                if number == self.result:
                    # Calculate the angle for this number
                    angle = i * angle_per_slot - self.wheel_position
                    result_angle_rad = math.radians(angle + angle_per_slot / 2)
                    
                    # Calculate position for highlight
                    highlight_x = center_x + (radius * 0.85) * math.cos(result_angle_rad)
                    highlight_y = center_y + (radius * 0.85) * math.sin(result_angle_rad)
                    
                    # Draw highlight circle
                    pygame.draw.circle(screen, (255, 255, 0), (int(highlight_x), int(highlight_y)), 25, 3)
                    break
        
        # Draw result
        if self.result is not None:
            result_color = self.number_colors[self.result]
            result_bg = (255, 255, 255) if result_color == (0, 0, 0) else (50, 50, 50)
            
            # Draw result box
            result_box = pygame.Rect(SCREEN_WIDTH // 2 - 100, center_y + radius + 30, 200, 60)
            pygame.draw.rect(screen, result_bg, result_box, border_radius=10)
            pygame.draw.rect(screen, result_color, result_box, 3, border_radius=10)
            
            result_text = bet_font.render(f"Result: {self.result}", True, result_color)
            screen.blit(result_text, (SCREEN_WIDTH // 2 - result_text.get_width() // 2, center_y + radius + 45))
        
        # Draw message
        if self.message and self.message_timer > 0:
            msg_font = pygame.font.SysFont(None, 32)
            msg_color = (100, 255, 100) if "WIN" in self.message else (255, 100, 100) if "LOSE" in self.message else TEXT_COLOR
            msg_text = msg_font.render(self.message, True, msg_color)
            screen.blit(msg_text, (SCREEN_WIDTH // 2 - msg_text.get_width() // 2, SCREEN_HEIGHT - 100))
        
        # Draw controls
        controls = [
            "CONTROLS:",
            "UP/DOWN: Change bet amount",
            "1: Bet RED   2: Bet BLACK   3: Bet GREEN (0)",
            "0-36: Bet on specific number",
            "SPACE: Spin wheel",
            "ESC: Exit game"
        ]
        
        for i, control in enumerate(controls):
            text = pygame.font.SysFont(None, 24).render(control, True, TEXT_COLOR)
            screen.blit(text, (SCREEN_WIDTH - 350, 100 + i * 40))