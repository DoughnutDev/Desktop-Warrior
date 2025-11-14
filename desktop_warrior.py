import pygame
import json
import random
import os
from datetime import datetime

# Initialize Pygame
pygame.init()

# Window settings
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 250
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
GRAY = (50, 50, 50)
TRANSPARENT = (1, 1, 1)  # Nearly black for transparency key

# Create window with transparency support
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.NOFRAME)
pygame.display.set_caption("Desktop Warrior")

# Set transparency color key (makes this color invisible)
# Note: True transparency requires platform-specific code
# For now, we'll use a dark background

clock = pygame.time.Clock()

# Game State
class GameState:
    def __init__(self):
        self.gold = 0
        self.player = {
            'hp': 100,
            'max_hp': 100,
            'damage': 10,
            'attack_speed': 1000,  # milliseconds
            'defense': 0,
            'weapon': 'wooden_sword',
            'x': 100,
            'y': SCREEN_HEIGHT - 80
        }
        self.enemies = []
        self.particles = []
        self.last_attack = 0
        self.last_spawn = 0
        
        # Shop items
        self.shop_weapons = [
            {'id': 'wooden_sword', 'name': 'Wooden Sword', 'damage': 10, 'cost': 0, 'owned': True},
            {'id': 'iron_sword', 'name': 'Iron Sword', 'damage': 25, 'cost': 100, 'owned': False},
            {'id': 'steel_axe', 'name': 'Steel Axe', 'damage': 50, 'cost': 500, 'owned': False},
            {'id': 'magic_staff', 'name': 'Magic Staff', 'damage': 100, 'cost': 2000, 'owned': False},
            {'id': 'legendary_blade', 'name': 'Legendary Blade', 'damage': 250, 'cost': 10000, 'owned': False}
        ]
        
        self.shop_open = False
        
    def save(self):
        """Save game state to file"""
        save_data = {
            'gold': self.gold,
            'player': self.player,
            'shop_weapons': self.shop_weapons
        }
        with open('savegame.json', 'w') as f:
            json.dump(save_data, f)
        print("Game saved!")
    
    def load(self):
        """Load game state from file"""
        if os.path.exists('savegame.json'):
            with open('savegame.json', 'r') as f:
                save_data = json.load(f)
                self.gold = save_data['gold']
                self.player = save_data['player']
                self.shop_weapons = save_data['shop_weapons']
            print("Game loaded!")
        else:
            print("No save file found, starting new game")

# Enemy class
class Enemy:
    def __init__(self, enemy_type):
        self.type = enemy_type['name']
        self.max_hp = enemy_type['hp']
        self.hp = self.max_hp
        self.damage = enemy_type['damage']
        self.gold_drop = enemy_type['gold']
        self.color = enemy_type['color']
        self.x = random.randint(300, SCREEN_WIDTH - 100)
        self.y = SCREEN_HEIGHT - 80
        self.speed = random.uniform(0.5, 1.5)
        self.direction = random.choice([-1, 1])
        self.size = random.randint(20, 35)
        
    def update(self):
        """Move enemy back and forth"""
        self.x += self.speed * self.direction
        if self.x < 200:
            self.direction = 1
        elif self.x > SCREEN_WIDTH - 100:
            self.direction = -1
    
    def draw(self, surface):
        """Draw enemy sprite"""
        # Draw simple circle enemy
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)
        
        # Draw HP bar
        bar_width = 40
        bar_height = 4
        bar_x = self.x - bar_width // 2
        bar_y = self.y - self.size - 10
        
        # Background
        pygame.draw.rect(surface, GRAY, (bar_x, bar_y, bar_width, bar_height))
        # Current HP
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(surface, GREEN, (bar_x, bar_y, bar_width * hp_ratio, bar_height))
        
        # Name
        font = pygame.font.Font(None, 16)
        text = font.render(self.type, True, WHITE)
        surface.blit(text, (self.x - text.get_width() // 2, bar_y - 15))
    
    def take_damage(self, amount):
        """Damage enemy and return True if killed"""
        self.hp -= amount
        return self.hp <= 0

# Particle class for damage numbers
class DamageParticle:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.lifetime = 60  # frames
        self.velocity_y = -2
        
    def update(self):
        self.y += self.velocity_y
        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self, surface):
        font = pygame.font.Font(None, 24)
        alpha = int(255 * (self.lifetime / 60))
        text = font.render(self.text, True, self.color)
        # Simple fade effect by reducing visibility over time
        surface.blit(text, (self.x, self.y))

# Player class
class Player:
    def __init__(self, game_state):
        self.game_state = game_state
        self.animation_frame = 0
        self.attacking = False
        self.attack_frame = 0
        
    def draw(self, surface):
        """Draw player stick figure"""
        x = self.game_state.player['x']
        y = self.game_state.player['y']
        
        # Stick figure
        # Head
        pygame.draw.circle(surface, WHITE, (x, y - 30), 8)
        # Body
        pygame.draw.line(surface, WHITE, (x, y - 22), (x, y), 3)
        
        # Arms (attacking animation)
        if self.attacking and self.attack_frame < 10:
            # Attacking pose
            pygame.draw.line(surface, WHITE, (x, y - 15), (x + 15, y - 10), 3)
            pygame.draw.line(surface, WHITE, (x, y - 15), (x - 10, y - 20), 3)
            # Weapon
            pygame.draw.line(surface, GOLD, (x + 15, y - 10), (x + 25, y - 5), 4)
        else:
            # Normal pose
            pygame.draw.line(surface, WHITE, (x, y - 15), (x - 12, y - 8), 3)
            pygame.draw.line(surface, WHITE, (x, y - 15), (x + 12, y - 8), 3)
            # Weapon at side
            pygame.draw.line(surface, GOLD, (x + 12, y - 8), (x + 18, y), 3)
        
        # Legs
        pygame.draw.line(surface, WHITE, (x, y), (x - 8, y + 15), 3)
        pygame.draw.line(surface, WHITE, (x, y), (x + 8, y + 15), 3)
        
        # HP Bar
        bar_width = 60
        bar_height = 6
        bar_x = x - bar_width // 2
        bar_y = y - 50
        
        pygame.draw.rect(surface, GRAY, (bar_x, bar_y, bar_width, bar_height))
        hp_ratio = self.game_state.player['hp'] / self.game_state.player['max_hp']
        pygame.draw.rect(surface, RED, (bar_x, bar_y, bar_width * hp_ratio, bar_height))
        
        # HP text
        font = pygame.font.Font(None, 16)
        hp_text = f"{self.game_state.player['hp']}/{self.game_state.player['max_hp']}"
        text = font.render(hp_text, True, WHITE)
        surface.blit(text, (x - text.get_width() // 2, bar_y - 15))
        
        # Update attack animation
        if self.attacking:
            self.attack_frame += 1
            if self.attack_frame > 15:
                self.attacking = False
                self.attack_frame = 0
    
    def attack(self):
        """Trigger attack animation"""
        self.attacking = True
        self.attack_frame = 0

# Enemy types
ENEMY_TYPES = [
    {'name': 'Slime', 'hp': 30, 'damage': 5, 'gold': 10, 'color': (100, 255, 100), 'weight': 25},
    {'name': 'Goblin', 'hp': 60, 'damage': 8, 'gold': 25, 'color': (255, 150, 50), 'weight': 15},
    {'name': 'Skeleton', 'hp': 100, 'damage': 12, 'gold': 50, 'color': (220, 220, 220), 'weight': 10},
    {'name': 'Orc', 'hp': 200, 'damage': 20, 'gold': 100, 'color': (150, 50, 50), 'weight': 4},
    {'name': 'Dragon', 'hp': 500, 'damage': 30, 'gold': 300, 'color': (200, 50, 255), 'weight': 1}
]

def spawn_enemy(game_state):
    """Spawn a weighted random enemy"""
    weights = [e['weight'] for e in ENEMY_TYPES]
    enemy_type = random.choices(ENEMY_TYPES, weights=weights)[0]
    enemy = Enemy(enemy_type)
    game_state.enemies.append(enemy)

def attack_enemy(game_state, player):
    """Player attacks the first enemy"""
    if len(game_state.enemies) > 0:
        target = game_state.enemies[0]
        damage = game_state.player['damage']
        
        # Trigger player attack animation
        player.attack()
        
        # Create damage particle
        particle = DamageParticle(target.x, target.y - 40, f"-{damage}", RED)
        game_state.particles.append(particle)
        
        # Apply damage
        if target.take_damage(damage):
            # Enemy killed
            game_state.gold += target.gold_drop
            gold_particle = DamageParticle(target.x, target.y - 40, f"+{target.gold_drop}g", GOLD)
            game_state.particles.append(gold_particle)
            game_state.enemies.pop(0)

def draw_ui(surface, game_state):
    """Draw UI elements"""
    font = pygame.font.Font(None, 32)
    
    # Gold display
    gold_text = font.render(f"Gold: {game_state.gold}", True, GOLD)
    surface.blit(gold_text, (10, 10))
    
    # Shop button
    button_rect = pygame.Rect(SCREEN_WIDTH - 120, 10, 100, 40)
    pygame.draw.rect(surface, GRAY, button_rect)
    pygame.draw.rect(surface, GOLD, button_rect, 2)
    button_text = font.render("SHOP", True, WHITE)
    surface.blit(button_text, (button_rect.x + 15, button_rect.y + 8))
    
    return button_rect

def draw_inventory(surface, game_state):
    inventory_bg = pygame.Surface((600, 400))
    inventory_bg.fill((20, 20, 20))
    inventory_bg.set_alpha(240)
    surface.blit(inventory_bg, (SCREEN_WIDTH // 2 - 300, SCREEN_HEIGHT // 2 - 200))
    
    #Inventory title
    font_title = pygame.font.Font(None, 48)
    title = font_title.render("My Inventory", True, GOLD)
    surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 2 - 180))

    #List Inventory
    font = pygame.font.Font(None, 24)
    y_offset = SCREEN_HEIGHT // 2 - 100

    button = []
    for weapon in game_state.inventory:
        name_text = font.render(weapon['name'], True, WHITE)
        damage_text = font.render(f"Damage: {weapon['damage']}", True, GREEN)
        cost_text = font.render(f"Cost: {weapon['OWNED']}", True, GOLD)

def draw_shop(surface, game_state):
    """Draw shop interface"""
    # Semi-transparent background
    shop_bg = pygame.Surface((600, 400))
    shop_bg.fill((20, 20, 20))
    shop_bg.set_alpha(240)
    surface.blit(shop_bg, (SCREEN_WIDTH // 2 - 300, SCREEN_HEIGHT // 2 - 200))
    
    # Shop title
    font_title = pygame.font.Font(None, 48)
    title = font_title.render("WEAPON SHOP", True, GOLD)
    surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 2 - 180))
    
    # List weapons
    font = pygame.font.Font(None, 24)
    y_offset = SCREEN_HEIGHT // 2 - 130
    
    buttons = []
    for weapon in game_state.shop_weapons:
        # Weapon info
        name_text = font.render(weapon['name'], True, WHITE)
        damage_text = font.render(f"Damage: {weapon['damage']}", True, GREEN)
        cost_text = font.render(f"Cost: {weapon['cost']}g", True, GOLD)
        
        surface.blit(name_text, (SCREEN_WIDTH // 2 - 250, y_offset))
        surface.blit(damage_text, (SCREEN_WIDTH // 2 - 100, y_offset))
        surface.blit(cost_text, (SCREEN_WIDTH // 2 + 50, y_offset))
        
        # Buy button
        button_rect = pygame.Rect(SCREEN_WIDTH // 2 + 150, y_offset - 5, 80, 30)
        can_afford = game_state.gold >= weapon['cost']
        
        if weapon['owned']:
            button_color = (0, 100, 0)
            button_text = "OWNED"
        elif can_afford:
            button_color = (0, 150, 0)
            button_text = "BUY"
            buttons.append((button_rect, weapon))
        else:
            button_color = (100, 0, 0)
            button_text = "BUY"
        
        pygame.draw.rect(surface, button_color, button_rect)
        pygame.draw.rect(surface, WHITE, button_rect, 2)
        btn_text = font.render(button_text, True, WHITE)
        surface.blit(btn_text, (button_rect.x + 15, button_rect.y + 5))
        
        y_offset += 50
    
    # Close button
    close_rect = pygame.Rect(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 + 150, 100, 40)
    pygame.draw.rect(surface, RED, close_rect)
    pygame.draw.rect(surface, WHITE, close_rect, 2)
    close_text = font.render("CLOSE", True, WHITE)
    surface.blit(close_text, (close_rect.x + 15, close_rect.y + 10))
    
    return buttons, close_rect

def buy_weapon(game_state, weapon):
    """Purchase a weapon"""
    if game_state.gold >= weapon['cost'] and not weapon['owned']:
        game_state.gold -= weapon['cost']
        weapon['owned'] = True
        game_state.player['weapon'] = weapon['id']
        game_state.player['damage'] = weapon['damage']
        game_state.save()

# Main game loop
def main():
    game_state = GameState()
    game_state.load()
    player = Player(game_state)
    
    running = True
    shop_buttons = []
    close_button = None
    shop_button = None
    inventory_button = None
    
    while running:
        current_time = pygame.time.get_ticks()
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_state.save()
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                # Check shop toggle
                if shop_button and shop_button.collidepoint(mouse_pos):
                    game_state.shop_open = not game_state.shop_open
                
                # Check shop buttons
                if game_state.shop_open:
                    if close_button and close_button.collidepoint(mouse_pos):
                        game_state.shop_open = False
                    
                    for button_rect, weapon in shop_buttons:
                        if button_rect.collidepoint(mouse_pos):
                            buy_weapon(game_state, weapon)
            
            # Keyboard shortcuts
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    game_state.save()
                if event.key == pygame.K_ESCAPE:
                    if game_state.shop_open:
                        game_state.shop_open = False
                    else:
                        game_state.save()
                        running = False
        
        # Game logic (when shop closed)
        if not game_state.shop_open:
            # Spawn enemies
            if current_time - game_state.last_spawn > 3000:
                if len(game_state.enemies) < 5:
                    spawn_enemy(game_state)
                game_state.last_spawn = current_time
            
            # Auto-attack
            if current_time - game_state.last_attack > game_state.player['attack_speed']:
                attack_enemy(game_state, player)
                game_state.last_attack = current_time
            
            # Update enemies
            for enemy in game_state.enemies:
                enemy.update()
            
            # Update particles
            game_state.particles = [p for p in game_state.particles if p.update()]
        
        # Drawing
        screen.fill((30, 30, 40))  # Dark background
        
        # Draw floor line
        pygame.draw.line(screen, (139, 69, 19), (0, SCREEN_HEIGHT - 30), (SCREEN_WIDTH, SCREEN_HEIGHT - 30), 4)
        
        # Draw game elements
        if not game_state.shop_open:
            for enemy in game_state.enemies:
                enemy.draw(screen)
            
            player.draw(screen)
            
            for particle in game_state.particles:
                particle.draw(screen)
        
        # Draw UI
        shop_button = draw_ui(screen, game_state)
        inventory_button = draw_ui(screen, game_state)
        
        # Draw shop if open
        if game_state.shop_open:
            shop_buttons, close_button = draw_shop(screen, game_state)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()

if __name__ == "__main__":
    main()