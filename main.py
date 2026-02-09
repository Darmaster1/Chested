import pygame
import sys
from config import *
from player import Player
from world import World
from chest import ChestManager
from building import MainBuilding
from wheel_of_fortune import WheelOfFortune
from games.roulette import RouletteGame
from games.dice import DiceGame
from games.blackjack import BlackjackGame
from games.slots import SlotMachine
from games.coinflip import CoinFlipGame

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Treasure Hunter Casino")
        self.clock = pygame.time.Clock()
        self.running = True
        self.font = pygame.font.SysFont(None, 32)
        self.small_font = pygame.font.SysFont(None, 24)
        
        # Game state
        self.state = "exploring"  # "exploring", "wheel_waiting", "wheel_spinning", "wheel_result", "in_building", "gaming"
        self.current_game = None
        
        # Initialize components
        self.world = World()
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.chest_manager = ChestManager(self.world)
        self.building = MainBuilding()
        self.wheel = WheelOfFortune()
        
        # Initialize mini-games
        self.games = {
            "roulette": RouletteGame(),
            "dice": DiceGame(),
            "blackjack": BlackjackGame(),
            "slots": SlotMachine(),
            "coinflip": CoinFlipGame()
        }
        
        # Game data
        self.money = INITIAL_MONEY
        self.last_chest_spawn = pygame.time.get_ticks()
        self.active_chest = None
        self.wheel_result = None
        self.result_display_time = 0
        self.current_game_name = None
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == "gaming":
                        self.state = "in_building"
                        self.current_game = None
                        self.current_game_name = None
                    elif self.state == "in_building":
                        self.state = "exploring"
                    elif self.state in ["wheel_waiting", "wheel_spinning", "wheel_result"]:
                        self.state = "exploring"
                        self.active_chest = None
                
                elif event.key == pygame.K_e:
                    self.handle_interaction()
                
                elif event.key == pygame.K_SPACE:
                    if self.state == "wheel_waiting":
                        self.state = "wheel_spinning"
                        self.wheel.spin()  # Just start the spin, don't get result yet
                    elif self.state == "wheel_result":
                        self.state = "exploring"
                        self.active_chest = None
            
            # Handle mouse clicks for building menu
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == "in_building":
                    self.handle_building_click(pygame.mouse.get_pos())
            
            # Pass events to current game
            if self.state == "gaming" and self.current_game:
                # For blackjack, we need to capture the result from handle_event
                if self.current_game_name == "blackjack":
                    result = self.current_game.handle_event(event)
                    if result != 0:
                        self.money += result
                        # Check if player can still afford to play
                        if self.money < MIN_BET:
                            self.state = "in_building"
                            self.current_game = None
                            self.current_game_name = None
                else:
                    self.current_game.handle_event(event)
    
    def handle_interaction(self):
        if self.state == "exploring":
            # Check for chest interaction
            for chest in self.chest_manager.chests:
                if chest.rect.colliderect(self.player.rect):
                    self.state = "wheel_waiting"
                    self.active_chest = chest
                    self.chest_manager.chests.remove(chest)
                    return
            
            # Check for building entry
            if self.building.rect.colliderect(self.player.rect):
                self.state = "in_building"
    
    def handle_building_click(self, mouse_pos):
        """Handle mouse clicks in the building menu"""
        # Check which game was clicked
        for i, (game_name, game) in enumerate(self.games.items()):
            game_rect = pygame.Rect(200, 150 + i * 100, 400, 80)
            if game_rect.collidepoint(mouse_pos):
                if self.money >= MIN_BET:
                    self.state = "gaming"
                    self.current_game = game
                    self.current_game_name = game_name
                    # Reset game state when starting
                    if hasattr(game, 'reset_game'):
                        game.reset_game()
                else:
                    print(f"Need at least ${MIN_BET} to play!")
                break
    
    def update(self):
        if self.state == "exploring":
            keys = pygame.key.get_pressed()
            self.player.update(keys)
            
            # Respawn chests periodically
            current_time = pygame.time.get_ticks()
            if current_time - self.last_chest_spawn > CHEST_RESPAWN_TIME:
                self.chest_manager.spawn_chests()
                self.last_chest_spawn = current_time
        
        elif self.state == "wheel_spinning":
            self.wheel.update()
            if not self.wheel.spinning:
                # Wheel stopped, get the result from the wheel
                self.state = "wheel_result"  # Use the result property
                self.wheel_result = self.wheel.result        
                
                money = self.active_chest.open(self.wheel_result)
                self.money += money
                self.result_display_time = pygame.time.get_ticks()
                print(f"Found {self.wheel_result} chest! Earned ${money}")
        
        elif self.state == "wheel_result":
            # Auto-return to exploring after 3 seconds
            current_time = pygame.time.get_ticks()
            if current_time - self.result_display_time > 3000:
                self.state = "exploring"
                self.active_chest = None
                self.wheel_result = None  # Reset for next time
        
        elif self.state == "gaming" and self.current_game:
            # For games that update continuously (like slots, roulette, dice, coinflip)
            result = self.current_game.update()
            if result is not None:
                self.money += result
                # Check if player can still afford to play
                if self.money < MIN_BET:
                    self.state = "in_building"
                    self.current_game = None
                    self.current_game_name = None
    
    def draw(self):
        self.screen.fill(BACKGROUND)
        
        if self.state == "exploring":
            self.world.draw(self.screen)
            self.chest_manager.draw(self.screen)
            self.building.draw(self.screen)
            self.player.draw(self.screen)
            
            # Draw HUD
            money_text = self.font.render(f"Money: ${self.money}", True, TEXT_COLOR)
            self.screen.blit(money_text, (10, 10))
            hint = self.small_font.render("Press E to interact with chests/building", True, TEXT_COLOR)
            self.screen.blit(hint, (10, 50))
        
        elif self.state in ["wheel_waiting", "wheel_spinning", "wheel_result"]:
            self.wheel.draw(self.screen)
            
            if self.state == "wheel_waiting":
                hint = self.font.render("Press SPACE to spin the wheel!", True, TEXT_COLOR)
                self.screen.blit(hint, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT - 100))
            elif self.state == "wheel_result":
                # Show result message with safety checks
                if self.wheel_result and self.wheel_result in CHEST_TIERS:
                    result_color = CHEST_TIERS[self.wheel_result]["color"]
                else:
                    result_color = (255, 255, 255)  # Default white
                
                # Make sure we have a valid chest with money attribute
                if self.active_chest and hasattr(self.active_chest, 'money'):
                    money_amount = self.active_chest.money
                    chest_type = self.wheel_result if self.wheel_result else "unknown"
                    result_message = f"You won ${money_amount} from a {chest_type} chest!"
                else:
                    result_message = "You won a prize!"
                
                result_text = self.font.render(result_message, True, result_color)
                self.screen.blit(result_text, (SCREEN_WIDTH // 2 - result_text.get_width() // 2, 20))
                
                continue_text = self.small_font.render("Press SPACE to continue or wait 3 seconds...", True, TEXT_COLOR)
                self.screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, SCREEN_HEIGHT - 50))
        
        elif self.state == "in_building":
            self.draw_building_menu()
        
        elif self.state == "gaming" and self.current_game:
            self.current_game.draw(self.screen)
            money_text = self.font.render(f"Money: ${self.money}", True, TEXT_COLOR)
            self.screen.blit(money_text, (10, 10))
        
        # Draw mouse cursor in building and gaming states
        if self.state in ["in_building", "gaming"]:
            mouse_pos = pygame.mouse.get_pos()
            pygame.draw.circle(self.screen, (255, 255, 255), mouse_pos, 5)
            pygame.draw.circle(self.screen, (0, 0, 0), mouse_pos, 5, 1)
        
        pygame.display.flip()
    
    def draw_building_menu(self):
        # Draw building background
        pygame.draw.rect(self.screen, BUILDING_COLOR, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # Title
        title = self.font.render("CASINO HALL - Choose a Game", True, (255, 215, 0))
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))
        
        # Draw money
        money_text = self.font.render(f"Your Money: ${self.money}", True, (255, 215, 0))
        self.screen.blit(money_text, (SCREEN_WIDTH - money_text.get_width() - 20, 20))
        
        # Draw game options
        mouse_pos = pygame.mouse.get_pos()
        for i, (game_name, game) in enumerate(self.games.items()):
            y_pos = 150 + i * 100
            rect = pygame.Rect(200, y_pos, 400, 80)
            
            # Check if mouse is hovering
            is_hovered = rect.collidepoint(mouse_pos)
            can_afford = self.money >= MIN_BET
            
            # Draw button with different colors based on state
            if not can_afford:
                color = (100, 100, 100)  # Grayed out
            elif is_hovered:
                color = (120, 95, 85)  # Lighter when hovered
            else:
                color = (86, 61, 51) if i % 2 == 0 else (96, 71, 61)
            
            pygame.draw.rect(self.screen, color, rect, border_radius=15)
            pygame.draw.rect(self.screen, (255, 215, 0), rect, 3, border_radius=15)
            
            # Draw game name
            name_color = (200, 200, 200) if can_afford else (150, 150, 150)
            name = self.font.render(game_name.capitalize(), True, name_color)
            self.screen.blit(name, (rect.centerx - name.get_width() // 2, y_pos + 20))
            
            # Draw min bet
            bet_text = self.small_font.render(f"Min bet: ${MIN_BET}", True, name_color)
            self.screen.blit(bet_text, (rect.centerx - bet_text.get_width() // 2, y_pos + 50))
            
            # Draw hover effect
            if is_hovered and can_afford:
                hover_text = self.small_font.render("Click to play!", True, (255, 215, 0))
                self.screen.blit(hover_text, (rect.centerx - hover_text.get_width() // 2, y_pos - 25))
        
        # Exit hint
        hint = self.small_font.render("Press ESC to exit building", True, TEXT_COLOR)
        self.screen.blit(hint, (10, SCREEN_HEIGHT - 40))
        
        # Instructions
        if self.money < MIN_BET:
            warning = self.font.render(f"You need at least ${MIN_BET} to play any game!", True, (255, 50, 50))
            self.screen.blit(warning, (SCREEN_WIDTH // 2 - warning.get_width() // 2, SCREEN_HEIGHT - 100))
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()