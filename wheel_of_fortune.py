import pygame
import random
import math
from config import *

class WheelOfFortune:
    def __init__(self):
        self.center_x = SCREEN_WIDTH // 2
        self.center_y = SCREEN_HEIGHT // 2
        self.radius = 250
        self.spinning = False
        self.angle = 0
        self.spin_speed = 0
        self.result = None
        self.target_angle = None  # For deterministic spinning
        
        # Progressive chance system
        self.base_weights = CHEST_BASE_WEIGHTS.copy()
        self.current_weights = CHEST_BASE_WEIGHTS.copy()
        self.misses_since_last = {tier: 0 for tier in CHEST_TIERS.keys()}
        
        # Define sections in order (counter-clockwise from 0 degrees/right side)
        # This order must match the visual drawing order
        self.sections = ["ruby", "diamond", "sapphire", "gold", "silver", "bronze"]
        
        # Pre-calculate section boundaries in degrees (counter-clockwise from 0 degrees)
        self.section_angles = []
        angle_per_section = 360 / len(self.sections)
        for i in range(len(self.sections)):
            start_angle = i * angle_per_section
            end_angle = (i + 1) * angle_per_section
            self.section_angles.append((start_angle, end_angle))
        
        self.section_colors = []
        # Ensure all colors are valid and in the same order
        for tier in self.sections:
            color = CHEST_TIERS[tier]["color"]
            clamped_color = (
                max(0, min(255, color[0])),
                max(0, min(255, color[1])),
                max(0, min(255, color[2]))
            )
            self.section_colors.append(clamped_color)
        
        # Calculate probabilities for display
        self.update_probabilities()
    
    def update_probabilities(self):
        total_weight = sum(self.current_weights.values())
        if total_weight == 0:
            total_weight = 1
        
        self.current_probabilities = {}
        for tier in self.sections:
            self.current_probabilities[tier] = (self.current_weights[tier] / total_weight) * 100
    
    def increase_chances(self, won_tier):
        if won_tier not in self.misses_since_last:
            return
        
        # Reset the won tier's misses and weight
        self.misses_since_last[won_tier] = 0
        self.current_weights[won_tier] = self.base_weights.get(won_tier, 1)
        
        # Increase misses for other tiers
        for tier in self.sections:
            if tier != won_tier and tier in self.misses_since_last:
                self.misses_since_last[tier] += 1
                base_weight = self.base_weights.get(tier, 1)
                increase = self.misses_since_last[tier] * CHEST_CHANCE_INCREASE_PER_MISS
                max_increase = base_weight * (MAX_CHEST_CHANCE_INCREASE / 100)
                self.current_weights[tier] = min(
                    base_weight + increase,
                    base_weight + max_increase
                )
        
        self.update_probabilities()
    
    def get_section_at_pointer(self):
        """Determine which section is currently at the pointer (top position)"""
        # The pointer is at 270 degrees (top) in pygame coordinates
        pointer_angle = 270
        
        # Calculate the angle on the wheel that's at the pointer
        # Since wheel rotates, we need to find the wheel angle at the pointer
        wheel_angle_at_pointer = (pointer_angle - self.angle) % 360
        
        # Find which section contains this angle
        for i, (start_angle, end_angle) in enumerate(self.section_angles):
            # Handle wrap-around for sections crossing 360 degrees
            if start_angle > end_angle:
                # Section wraps around 0 degrees
                if wheel_angle_at_pointer >= start_angle or wheel_angle_at_pointer <= end_angle:
                    return self.sections[i]
            else:
                # Normal case
                if start_angle <= wheel_angle_at_pointer < end_angle:
                    return self.sections[i]
        
        # Fallback: return the first section if something went wrong
        return self.sections[0]
    
    def spin(self):
        # Choose a random section based on weights
        tiers = list(self.current_weights.keys())
        weights = list(self.current_weights.values())
        target_section = random.choices(tiers, weights=weights, k=1)[0]
        
        # Find the index of the target section
        target_index = self.sections.index(target_section)
        
        # Calculate the target angle so that this section lands at the pointer (270 degrees)
        # We want the section to be centered at the pointer
        angle_per_section = 360 / len(self.sections)
        section_center = (target_index * angle_per_section + angle_per_section / 2) % 360
        
        # We want the section center to be at 270 degrees (pointer)
        # So: section_center - self.angle = 270 (mod 360)
        # Therefore: self.angle = section_center - 270 (mod 360)
        target_wheel_angle = (section_center - 270) % 360
        
        # Add multiple full rotations for visual effect
        full_rotations = random.randint(5, 8) * 360
        self.target_angle = target_wheel_angle + full_rotations
        
        # Set initial spin speed based on distance to travel
        distance = (self.target_angle - self.angle) % 360
        if distance < 0:
            distance += 360
        self.spin_speed = random.uniform(15, 25)  # Start with good speed
        
        self.spinning = True
        self.result = None
        
        # Return the predetermined result for immediate feedback
        return target_section
    
    def update(self):
        if self.spinning:
            # Apply friction to slow down
            self.spin_speed *= 0.993  # Slightly slower deceleration
            
            # Update angle
            self.angle = (self.angle + self.spin_speed) % 360
            
            # Check if we should stop
            if self.spin_speed < 0.3:
                self.spinning = False
                self.spin_speed = 0
                
                # Get the final result
                self.result = self.get_section_at_pointer()
                
                # Update progressive chances with the actual result
                self.increase_chances(self.result)
    
    def clamp_color(self, r, g, b):
        return (
            max(0, min(255, r)),
            max(0, min(255, g)),
            max(0, min(255, b))
        )
    
    def draw_probability_table(self, screen):
        # Draw background for probability table
        table_x = SCREEN_WIDTH - 300
        table_y = 100
        table_width = 280
        table_height = 400
        
        # Draw table background
        pygame.draw.rect(screen, (40, 40, 60), 
                        (table_x, table_y, table_width, table_height))
        pygame.draw.rect(screen, (255, 215, 0), 
                        (table_x, table_y, table_width, table_height), 3)
        
        # Draw title
        font = pygame.font.SysFont(None, 28)
        title = font.render("CHEST PROBABILITIES", True, (255, 215, 0))
        screen.blit(title, (table_x + table_width//2 - title.get_width()//2, table_y + 10))
        
        # Draw headers
        header_font = pygame.font.SysFont(None, 22)
        headers = ["TIER", "CHANCE", "MISSES"]
        for i, header in enumerate(headers):
            text = header_font.render(header, True, (200, 200, 255))
            screen.blit(text, (table_x + 20 + i * 90, table_y + 50))
        
        # Draw separator line
        pygame.draw.line(screen, (255, 215, 0), 
                        (table_x + 10, table_y + 80), 
                        (table_x + table_width - 10, table_y + 80), 2)
        
        # Draw each tier's probability
        row_font = pygame.font.SysFont(None, 20)
        for i, tier in enumerate(self.sections):
            y_pos = table_y + 100 + i * 35
            
            # Tier name with color
            tier_color = CHEST_TIERS[tier]["color"]
            tier_text = row_font.render(tier.capitalize(), True, tier_color)
            screen.blit(tier_text, (table_x + 20, y_pos))
            
            # Probability
            prob = self.current_probabilities.get(tier, 0)
            prob_text = row_font.render(f"{prob:.1f}%", True, (255, 255, 255))
            screen.blit(prob_text, (table_x + 110, y_pos))
            
            # Misses since last win
            misses = self.misses_since_last.get(tier, 0)
            misses_text = row_font.render(str(misses), True, (255, 200, 100))
            screen.blit(misses_text, (table_x + 200, y_pos))
            
            # Draw a small progress bar for probability
            bar_width = 60
            bar_height = 10
            bar_x = table_x + 110
            bar_y = y_pos + 15
            
            # Background bar
            pygame.draw.rect(screen, (50, 50, 70), 
                           (bar_x, bar_y, bar_width, bar_height))
            
            # Filled portion based on probability
            max_prob = max(self.current_probabilities.values()) if self.current_probabilities else 1
            fill_width = (prob / max(1, max_prob)) * bar_width
            pygame.draw.rect(screen, tier_color, 
                           (bar_x, bar_y, fill_width, bar_height))
        
        # Draw explanation
        exp_font = pygame.font.SysFont(None, 16)
        explanation = [
            "Chances increase for tiers",
            "you haven't found recently.",
            "When you find a tier,",
            "its chance resets to base."
        ]
        
        for i, line in enumerate(explanation):
            text = exp_font.render(line, True, (180, 180, 200))
            screen.blit(text, (table_x + 20, table_y + table_height - 80 + i * 20))
    
    def draw(self, screen):
        # Draw wheel background
        pygame.draw.circle(screen, (30, 30, 40), (self.center_x, self.center_y), self.radius + 20)
        pygame.draw.circle(screen, (20, 20, 30), (self.center_x, self.center_y), self.radius + 10)
        
        # Draw wheel sections
        angle_per_section = 360 / len(self.sections)
        
        for i, (tier, color) in enumerate(zip(self.sections, self.section_colors)):
            # Calculate angles for this section (counter-clockwise)
            start_angle_deg = self.angle + i * angle_per_section
            end_angle_deg = start_angle_deg + angle_per_section
            
            start_angle = math.radians(start_angle_deg)
            end_angle = math.radians(end_angle_deg)
            
            # Draw section
            points = [(self.center_x, self.center_y)]
            for angle in [start_angle, end_angle]:
                x = self.center_x + self.radius * math.cos(angle)
                y = self.center_y + self.radius * math.sin(angle)
                points.append((x, y))
            
            pygame.draw.polygon(screen, color, points)
            
            # Draw border
            border_color = self.clamp_color(color[0] - 20, color[1] - 20, color[2] - 20)
            pygame.draw.polygon(screen, border_color, points, 2)
            
            # Draw tier name at the center of the section
            mid_angle = start_angle + (end_angle - start_angle) / 2
            text_x = self.center_x + (self.radius * 0.6) * math.cos(mid_angle)
            text_y = self.center_y + (self.radius * 0.6) * math.sin(mid_angle)
            
            font = pygame.font.SysFont(None, 24)
            text = font.render(tier.capitalize(), True, (255, 255, 255))
            text_rect = text.get_rect(center=(text_x, text_y))
            
            # Rotate text to be readable (facing outward)
            text_rotation = -math.degrees(mid_angle)
            rotated_text = pygame.transform.rotate(text, text_rotation)
            rotated_rect = rotated_text.get_rect(center=(text_x, text_y))
            screen.blit(rotated_text, rotated_rect)
            
            # Draw probability inside wheel
            prob_font = pygame.font.SysFont(None, 18)
            prob = self.current_probabilities[tier]
            prob_text = prob_font.render(f"{prob:.1f}%", True, (255, 255, 200))
            prob_x = self.center_x + (self.radius * 0.3) * math.cos(mid_angle)
            prob_y = self.center_y + (self.radius * 0.3) * math.sin(mid_angle)
            screen.blit(prob_text, (prob_x - 20, prob_y - 10))
        
        # Draw center circle
        pygame.draw.circle(screen, (50, 50, 60), (self.center_x, self.center_y), 40)
        pygame.draw.circle(screen, (255, 215, 0), (self.center_x, self.center_y), 40, 4)
        
        # Draw pointer at the TOP (12 o'clock position)
        pointer_x = self.center_x
        pointer_y = self.center_y - self.radius - 20
        
        # Draw triangular pointer
        pointer_points = [
            (pointer_x, pointer_y),
            (pointer_x - 20, pointer_y + 20),
            (pointer_x + 20, pointer_y + 20)
        ]
        pygame.draw.polygon(screen, (255, 50, 50), pointer_points)
        
        # Highlight section at pointer if wheel is spinning
        if self.spinning:
            # Draw a highlight on the section at the pointer
            pointer_angle_rad = math.radians(270)  # Pointer is at top (270 degrees)
            highlight_x = self.center_x + (self.radius + 5) * math.cos(pointer_angle_rad)
            highlight_y = self.center_y + (self.radius + 5) * math.sin(pointer_angle_rad)
            pygame.draw.circle(screen, (255, 255, 255, 128), (int(highlight_x), int(highlight_y)), 10)
        
        # Draw probability table
        self.draw_probability_table(screen)
        
        # Draw result if wheel has stopped
        if not self.spinning and self.result:
            result_font = pygame.font.SysFont(None, 48)
            
            if self.result in CHEST_TIERS:
                result_color = CHEST_TIERS[self.result]["color"]
                result_text = result_font.render(f"{self.result.upper()} CHEST!", True, result_color)
                screen.blit(result_text, (self.center_x - result_text.get_width() // 2, 50))
                
                # Show money range for this tier
                money_range = CHEST_TIERS[self.result]["money_range"]
                range_text = pygame.font.SysFont(None, 36).render(
                    f"Value: ${money_range[0]} - ${money_range[1]}", True, (255, 255, 255)
                )
                screen.blit(range_text, (self.center_x - range_text.get_width() // 2, self.center_y + 300))
            
            # Draw instruction
            instruction_font = pygame.font.SysFont(None, 32)
            instruction_text = instruction_font.render("Press SPACE to continue", True, (200, 200, 255))
            screen.blit(instruction_text, (self.center_x - instruction_text.get_width() // 2, self.center_y + 350))