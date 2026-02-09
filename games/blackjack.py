import pygame
import random
from config import *

class BlackjackGame:
    def __init__(self):
        self.reset_game()
        self.bet_amount = MIN_BET
        self.message = ""
        self.message_timer = 0
        self.last_action = ""
        self.game_result = 0  # NEW: Store the game result
    
    def reset_game(self):
        self.deck = self.create_deck()
        self.player_hand = []
        self.dealer_hand = []
        self.player_score = 0
        self.dealer_score = 0
        self.game_over = False
        self.message = ""
        self.message_timer = 0
        self.last_action = ""
        self.game_result = 0
        self.deal_initial_cards()
    
    def create_deck(self):
        suits = ['♠', '♥', '♦', '♣']
        values = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        deck = []
        for suit in suits:
            for value in values:
                deck.append((value, suit))
        random.shuffle(deck)
        return deck
    
    def deal_initial_cards(self):
        for _ in range(2):
            self.player_hand.append(self.deck.pop())
            self.dealer_hand.append(self.deck.pop())
        self.calculate_scores()
    
    def calculate_scores(self):
        self.player_score = self.calculate_hand_value(self.player_hand)
        self.dealer_score = self.calculate_hand_value(self.dealer_hand)
    
    def calculate_hand_value(self, hand):
        value = 0
        aces = 0
        
        for card_value, _ in hand:
            if card_value in ['J', 'Q', 'K']:
                value += 10
            elif card_value == 'A':
                value += 11
                aces += 1
            else:
                value += int(card_value)
        
        # Adjust for aces if over 21
        while value > 21 and aces > 0:
            value -= 10
            aces -= 1
        
        return value
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if not self.game_over:
                if event.key == pygame.K_h:  # Hit
                    return self.hit()
                elif event.key == pygame.K_s:  # Stand
                    return self.stand()
            if event.key == pygame.K_r:  # Restart
                self.reset_game()
                return 0
            if event.key == pygame.K_UP:
                self.bet_amount = min(self.bet_amount + 10, 1000)
            elif event.key == pygame.K_DOWN:
                self.bet_amount = max(MIN_BET, self.bet_amount - 10)
        return 0
    
    def hit(self):
        if self.player_score < 21:
            self.player_hand.append(self.deck.pop())
            self.calculate_scores()
            self.last_action = "HIT"
            if self.player_score > 21:
                self.game_over = True
                self.message = "Bust! You lose."
                self.message_timer = 120
                self.game_result = -self.bet_amount
                return self.game_result
        return 0
    
    def stand(self):
        self.game_over = True
        self.last_action = "STAND"
        
        # Dealer draws until 17 or higher
        while self.dealer_score < 17:
            self.dealer_hand.append(self.deck.pop())
            self.calculate_scores()
        
        if self.dealer_score > 21:
            self.message = "Dealer busts! You win!"
            self.message_timer = 120
            self.game_result = self.bet_amount
        elif self.player_score > self.dealer_score:
            self.message = "You win!"
            self.message_timer = 120
            self.game_result = self.bet_amount
        elif self.player_score < self.dealer_score:
            self.message = "You lose."
            self.message_timer = 120
            self.game_result = -self.bet_amount
        else:
            self.message = "Push (Tie)."
            self.message_timer = 120
            self.game_result = 0
        
        return self.game_result
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        
        # Check if we have a pending result to return
        if self.game_result != 0 and self.game_over:
            result = self.game_result
            self.game_result = 0  # Reset after getting
            return result
        return None
    
    def draw_card(self, screen, x, y, card_value, suit, hidden=False):
        card_width, card_height = 70, 100
        rect = pygame.Rect(x, y, card_width, card_height)
        
        if hidden:
            pygame.draw.rect(screen, (30, 100, 200), rect, border_radius=8)
            pygame.draw.rect(screen, (20, 80, 180), rect, 3, border_radius=8)
            # Draw pattern
            for i in range(5):
                for j in range(7):
                    if (i + j) % 2 == 0:
                        pygame.draw.circle(screen, (50, 120, 220), 
                                         (x + 10 + i * 10, y + 10 + j * 12), 2)
        else:
            # Card background
            pygame.draw.rect(screen, (255, 255, 255), rect, border_radius=8)
            pygame.draw.rect(screen, (0, 0, 0), rect, 2, border_radius=8)
            
            # Card value and suit
            font = pygame.font.SysFont(None, 24)
            value_color = (255, 0, 0) if suit in ['♥', '♦'] else (0, 0, 0)
            
            # Top left
            value_text = font.render(card_value, True, value_color)
            suit_text = font.render(suit, True, value_color)
            screen.blit(value_text, (x + 5, y + 5))
            screen.blit(suit_text, (x + 5, y + 25))
            
            # Large suit in center
            large_font = pygame.font.SysFont(None, 48)
            large_suit = large_font.render(suit, True, value_color)
            screen.blit(large_suit, (x + card_width // 2 - 12, y + card_height // 2 - 24))
    
    def draw(self, screen):
        screen.fill((0, 100, 0))  # Green felt background
        
        # Title
        font = pygame.font.SysFont(None, 48)
        title = font.render("BLACKJACK", True, (255, 215, 0))
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        
        # Bet amount
        bet_font = pygame.font.SysFont(None, 36)
        bet_text = bet_font.render(f"Bet: ${self.bet_amount}", True, (255, 255, 255))
        screen.blit(bet_text, (50, 100))
        
        # Dealer's hand
        dealer_font = pygame.font.SysFont(None, 32)
        dealer_text = dealer_font.render("Dealer's Hand:", True, (255, 255, 255))
        screen.blit(dealer_text, (50, 150))
        
        dealer_x = 50
        for i, card in enumerate(self.dealer_hand):
            if i == 0 and not self.game_over:
                self.draw_card(screen, dealer_x, 190, "?", "?", True)
            else:
                value, suit = card
                self.draw_card(screen, dealer_x, 190, value, suit)
            dealer_x += 80
        
        # Player's hand
        player_text = dealer_font.render("Your Hand:", True, (255, 255, 255))
        screen.blit(player_text, (50, 320))
        
        player_x = 50
        for value, suit in self.player_hand:
            self.draw_card(screen, player_x, 360, value, suit)
            player_x += 80
        
        # Scores
        score_font = pygame.font.SysFont(None, 36)
        if self.game_over:
            dealer_score_text = score_font.render(f"Dealer: {self.dealer_score}", True, (255, 255, 255))
        else:
            # Show only first card value for dealer
            if self.dealer_hand:
                first_card_value = self.dealer_hand[0][0]
                if first_card_value in ['J', 'Q', 'K', 'A']:
                    dealer_value = 10 if first_card_value != 'A' else 11
                else:
                    dealer_value = int(first_card_value)
                dealer_score_text = score_font.render(f"Dealer: {dealer_value} + ?", True, (255, 255, 255))
            else:
                dealer_score_text = score_font.render(f"Dealer: ?", True, (255, 255, 255))
        
        player_score_text = score_font.render(f"You: {self.player_score}", True, (255, 255, 255))
        
        screen.blit(dealer_score_text, (SCREEN_WIDTH - 200, 190))
        screen.blit(player_score_text, (SCREEN_WIDTH - 200, 360))
        
        # Message
        if self.message and self.message_timer > 0:
            msg_font = pygame.font.SysFont(None, 40)
            msg_color = (100, 255, 100) if "win" in self.message.lower() else (255, 100, 100) if "lose" in self.message.lower() else (255, 215, 0)
            msg_text = msg_font.render(self.message, True, msg_color)
            screen.blit(msg_text, (SCREEN_WIDTH // 2 - msg_text.get_width() // 2, 500))
        
        # Last action
        if self.last_action:
            action_font = pygame.font.SysFont(None, 28)
            action_text = action_font.render(f"Last action: {self.last_action}", True, (200, 200, 255))
            screen.blit(action_text, (50, 480))
        
        # Controls
        controls = [
            "H: Hit",
            "S: Stand",
            "R: Restart/New Game",
            "UP/DOWN: Change bet",
            "ESC: Exit game"
        ]
        
        for i, control in enumerate(controls):
            text = pygame.font.SysFont(None, 24).render(control, True, (255, 255, 255))
            screen.blit(text, (SCREEN_WIDTH - 250, 100 + i * 40))