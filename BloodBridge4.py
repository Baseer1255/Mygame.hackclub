import pygame
import sys
import math
import random
import os
from pygame import mixer
import json


# ===============================
# ASCII Knight Sprite Generator (Colorized ANSI in console)
# ===============================
RESET = "\033[0m"
RED = "\033[91m"
YELLOW = "\033[93m"
GREY = "\033[90m"
WHITE_ANSI = "\033[97m"
CYAN = "\033[96m"

def colorize(text, color_map):
    colored_text = ""
    for char in text:
        if char in color_map:
            colored_text += color_map[char] + char + RESET
        else:
            if char != ' ':
                colored_text += GREY + char + RESET
            else:
                colored_text += char
    return colored_text

def draw_knight_sprite():
    print(YELLOW + "--- The Ironclad Guardian ---" + RESET)
    color_map = {
        '^': RED,
        '#': WHITE_ANSI,
        'O': YELLOW,
        '=': WHITE_ANSI,
        '~': CYAN,
    }
    print(colorize("        ^        ", color_map))
    print(colorize("      /###\\      ", color_map))
    print(colorize("     | O O |     ", color_map))
    print(colorize("     \\-----/     ", color_map))
    print(colorize("   /==========\\  ", color_map))
    print(colorize("  |   ( O )   |", color_map) + GREY + "  <--- Lance/Sword Tip" + RESET)
    print(colorize("  | |#######| |  ", color_map))
    print(colorize("  | |~~~~~~~| |  ", color_map))
    print(colorize("  | | | | | | |  ", color_map))
    print(colorize("  | | | | | | |  ", color_map))
    print(colorize("  \\ |_______| /  ", color_map))
    print(GREY + "  ==================" + RESET)
    print(f"\n{YELLOW}Sprite Key (Colorized):{RESET}")
    print(f" {RED}^ {RESET}: Helmet Crest")
    print(f" {WHITE_ANSI}# {RESET}: Heavy Armor (Steel)")
    print(f" {YELLOW}O {RESET}: Shield Emblem (Gold)")
    print(f" {WHITE_ANSI}= {RESET}: Arms/Gauntlets")
    print(f" {CYAN}~ {RESET}: Chain Mail/Padding")
    print("\nLaunching Blood Bridges...\n")

# Show splash in terminal if interactive
if __name__ == "__main__" and sys.stdout.isatty():
    draw_knight_sprite()

# ===============================
# Pygame Initialization
# ===============================
pygame.init()
mixer_available = True
try:
    mixer.init()
except Exception:
    mixer_available = False
    print("Warning: pygame.mixer failed to initialize — sounds will be disabled.")

# Constants
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
FPS = 60
GRAVITY = 0.5
PLAYER_SPEED = 5
JUMP_FORCE = -12
TILE_SIZE = 40

# Colors (RGB)
BLACK = (0, 0, 0)
DARK_GRAY = (30, 30, 30)
DARK_PURPLE = (20, 10, 30)
RED = (180, 0, 0)
CRIMSON = (200, 40, 40)
DARK_RED = (100, 0, 0)
GOLD = (255, 215, 0)
GREEN = (50, 200, 50)
BLUE = (70, 130, 180)
WHITE = (255, 255, 255)
PURPLE = (160, 60, 180)
ORANGE = (230, 120, 20)

# Create screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Blood Bridges: Echoes of the Forsaken — Full")
clock = pygame.time.Clock()

# Fonts
font_small = pygame.font.Font(None, 20)
font_medium = pygame.font.Font(None, 28)
font_large = pygame.font.Font(None, 56)

# ===============================
# Asset & Sound Loaders (try multiple paths)
# ===============================
ASSET_DIR = "assets"

def try_load_image(name):
    if not name:
        return None
    paths = [
        os.path.join(".", name),
        os.path.join(ASSET_DIR, name),
        os.path.join("/mnt/data", name),
        os.path.join("/mnt/data", ASSET_DIR, name),
    ]
    for p in paths:
        try:
            if os.path.exists(p):
                return pygame.image.load(p).convert_alpha()
        except Exception:
            try:
                # final attempt
                return pygame.image.load(p).convert_alpha()
            except Exception:
                pass
    return None

def try_load_sound(name):
    if not mixer_available:
        return None
    paths = [
        os.path.join(".", name),
        os.path.join(ASSET_DIR, name),
        os.path.join("/mnt/data", name),
        os.path.join("/mnt/data", ASSET_DIR, name),
    ]
    for p in paths:
        try:
            if os.path.exists(p):
                return pygame.mixer.Sound(p)
        except Exception:
            try:
                return pygame.mixer.Sound(p)
            except Exception:
                pass
    return None

# Try load key images
sprite_player = try_load_image("player.png")
sprite_slime = try_load_image("slime.png")
sprite_knight = try_load_image("knight.png")
sprite_coin = try_load_image("coin.png")
sprite_tile = try_load_image("tile_ground.png")
sprite_door = try_load_image("door.png")

# Load sounds
SOUNDS = {}
SOUNDS['bridge'] = try_load_sound("bridge.wav")
SOUNDS['clear'] = try_load_sound("clear.wav")
SOUNDS['door'] = try_load_sound("door.wav")
SOUNDS['gameover'] = try_load_sound("gameover.wav")
SOUNDS['sacrifice'] = try_load_sound("sacrifice.wav")
SOUNDS['trap'] = try_load_sound("trap.wav")

def play_sound(key, volume=1.0):
    try:
        snd = SOUNDS.get(key)
        if snd:
            snd.set_volume(max(0.0, min(1.0, volume)))
            snd.play()
    except Exception:
        pass

# ===============================
# Game Classes
# ===============================
class Particle:
    def __init__(self, x, y, color, velocity_range=(-2, 2), life_range=(20, 60)):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(*velocity_range)
        self.vy = random.uniform(*velocity_range)
        self.life = random.randint(*life_range)
        self.size = random.randint(2, 5)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.vy += 0.1  # gravity
        return self.life <= 0
    
    def draw(self, surface, camera_x):
        alpha = min(255, max(0, self.life * 4))
        if len(self.color) == 4:
            color_with_alpha = (*self.color[:3], alpha)
        else:
            color_with_alpha = (*self.color, alpha)
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(s, color_with_alpha, (self.size//2, self.size//2), self.size//2)
        surface.blit(s, (self.x - camera_x, self.y))

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 16
        self.height = 16
        self.collected = False
        self.spin_angle = 0
    
    def update(self, player, particles):
        if not self.collected:
            if (player.x < self.x + self.width and
                player.x + player.width > self.x and
                player.y < self.y + self.height and
                player.y + player.height > self.y):
                self.collected = True
                player.coins += 1
                for _ in range(8):
                    particles.append(Particle(self.x + self.width//2, self.y + self.height//2, GOLD))
    
    def draw(self, surface, camera_x):
        if not self.collected:
            if sprite_coin:
                sw = sprite_coin.get_width()
                sh = sprite_coin.get_height()
                surface.blit(sprite_coin, (self.x - camera_x - (sw-self.width)//2, self.y - (sh-self.height)//2))
            else:
                size = 8 + math.sin(pygame.time.get_ticks() * 0.01) * 2
                pygame.draw.circle(surface, GOLD,
                                  (int(self.x - camera_x + self.width//2), int(self.y + self.height//2)),
                                  int(size))

class Platform:
    def __init__(self, x, y, width, height, is_bridge=False, color=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.is_bridge = is_bridge
        self.life = 1800 if is_bridge else float('inf')  # 30 sec if bridge
        self.pulse_offset = random.random() * math.pi * 2
        self.color = color or DARK_GRAY
    
    def update(self):
        if self.is_bridge:
            self.life -= 1
            return self.life <= 0
        return False
    
    def draw(self, surface, camera_x):
        if self.is_bridge:
            pulse = 0.8 + 0.2 * math.sin(pygame.time.get_ticks() * 0.005 + self.pulse_offset)
            base = self.color
            color = (min(255, int(base[0]*pulse)), min(255, int(base[1]*pulse)), min(255, int(base[2]*pulse)))
            pygame.draw.rect(surface, color, (self.x - camera_x, self.y, self.width, self.height))
            for i in range(0, self.width, 8):
                vein_width = random.randint(1, 3)
                vein_height = random.randint(2, max(2, self.height-4))
                vein_y = self.y + random.randint(2, max(2, self.height - vein_height - 2))
                vein_color = (int(color[0]*0.7), int(color[1]*0.7), int(color[2]*0.7))
                pygame.draw.rect(surface, vein_color, (self.x - camera_x + i, vein_y, vein_width, vein_height))
        else:
            if sprite_tile:
                tx = int(self.x - camera_x)
                tw = sprite_tile.get_width()
                for i in range(0, self.width, tw):
                    surface.blit(sprite_tile, (tx + i, self.y - (sprite_tile.get_height() - self.height)))
            else:
                pygame.draw.rect(surface, self.color, (self.x - camera_x, self.y, self.width, self.height))
                for i in range(0, self.width, 10):
                    for j in range(0, self.height, 10):
                        if random.random() > 0.7:
                            stone_color = (max(0, DARK_GRAY[0] + random.randint(-10, 10)),
                                          max(0, DARK_GRAY[1] + random.randint(-10, 10)),
                                          max(0, DARK_GRAY[2] + random.randint(-10, 10)))
                            pygame.draw.rect(surface, stone_color, (self.x - camera_x + i, self.y + j, 8, 8))

class Spike:
    def __init__(self, x, y, width, color=RED):
        self.x = x
        self.y = y
        self.width = width
        self.height = 20
        self.color = color
    
    def update(self, player):
        if (player.x < self.x + self.width and
            player.x + player.width > self.x and
            player.y + player.height > self.y and
            player.y < self.y + self.height):
            play_sound('trap', volume=0.6)
            player.take_damage(20)
    
    def draw(self, surface, camera_x):
        spike_width = max(6, self.width // 5)
        num_spikes = max(1, self.width // spike_width)
        for i in range(num_spikes):
            px = self.x - camera_x + i * spike_width
            points = [(px, self.y + self.height), (px + spike_width/2, self.y), (px + spike_width, self.y + self.height)]
            pygame.draw.polygon(surface, self.color, points)

class Enemy:
    def __init__(self, x, y, width, height, speed, health, damage, color=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = speed
        self.health = health
        self.damage = damage
        self.vx = 0
        self.vy = 0
        self.direction = 1
        self.on_ground = False
        self.color = color or (200, 200, 200)
    
    def take_damage(self, amount):
        self.health -= amount
        return self.health <= 0
    
    def check_collision(self, platforms):
        self.on_ground = False
        for platform in platforms:
            if (self.x + self.width > platform.x and
                self.x < platform.x + platform.width and
                self.y + self.height > platform.y and
                self.y < platform.y + platform.height):
                if self.vy > 0:
                    self.y = platform.y - self.height
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    self.y = platform.y + platform.height
                    self.vy = 0
    
    def draw_health_bar(self, surface, camera_x):
        if self.health < 100:
            bar_width = self.width
            health_ratio = max(0, min(1, self.health / 100.0))
            pygame.draw.rect(surface, RED, (self.x - camera_x, self.y - 10, bar_width, 5))
            pygame.draw.rect(surface, GREEN, (self.x - camera_x, self.y - 10, int(bar_width * health_ratio), 5))

class Slime(Enemy):
    def __init__(self, x, y, theme_color=GREEN, difficulty_mult=1.0):
        base_health = int(30 * difficulty_mult)
        base_speed = 2 * difficulty_mult
        base_damage = int(6 * difficulty_mult)
        super().__init__(x, y, 28, 18, base_speed, base_health, base_damage, color=theme_color)
        self.jump_timer = 0
        self.squish = 0
    
    def update(self, player, platforms, particles):
        self.jump_timer += 1
        if player.x > self.x:
            self.vx = self.speed
            self.direction = 1
        else:
            self.vx = -self.speed
            self.direction = -1
        if self.jump_timer > max(30, int(60 / max(0.5, self.speed))) and self.on_ground:
            self.vy = -8 * max(0.8, self.speed/2)
            self.jump_timer = 0
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy
        self.check_collision(platforms)
        if not self.on_ground:
            self.squish = min(1.0, self.squish + 0.1)
        else:
            self.squish = max(0.0, self.squish - 0.1)
        if (player.x < self.x + self.width and
            player.x + player.width > self.x and
            player.y < self.y + self.height and
            player.y + player.height > self.y):
            player.take_damage(self.damage)
            self.vx = -self.vx * 2
            self.vy = -4
    
    def draw(self, surface, camera_x):
        if sprite_slime:
            img = sprite_slime.copy()
            tint = pygame.Surface(img.get_size(), pygame.SRCALPHA)
            tint.fill((*self.color, 0))
            try:
                img.blit(tint, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
            except Exception:
                pass
            sw, sh = img.get_size()
            surface.blit(img, (self.x - camera_x - (sw-self.width)//2, self.y - (sh-self.height)//2))
        else:
            height_mod = int(self.height * (1 - self.squish * 0.3))
            width_mod = int(self.width * (1 + self.squish * 0.2))
            y_offset = self.height - height_mod
            pygame.draw.ellipse(surface, self.color,
                                (self.x - camera_x - (width_mod - self.width)//2, self.y + y_offset, width_mod, height_mod))
            highlight_x = self.x - camera_x + (width_mod * 0.3 if self.direction > 0 else width_mod * 0.7)
            pygame.draw.ellipse(surface, (min(255, self.color[0]+40), min(255, self.color[1]+40), min(255, self.color[2]+40)),
                                (highlight_x - 4, self.y + y_offset + 4, 8, 8))
        self.draw_health_bar(surface, camera_x)
    
    def die(self, particles):
        for _ in range(3):
            particles.append(Particle(self.x + self.width//2, self.y + self.height//2, GOLD))
        return 3

class Knight(Enemy):
    def __init__(self, x, y, theme_color=BLUE, difficulty_mult=1.0):
        base_health = int(100 * difficulty_mult)
        base_speed = 1 * difficulty_mult
        base_damage = int(20 * difficulty_mult)
        super().__init__(x, y, 32, 48, base_speed, base_health, base_damage, color=theme_color)
        self.attack_timer = 0
        self.attacking = False
    
    def update(self, player, platforms, particles):
        self.vx = self.speed * self.direction
        if random.random() < 0.01:
            self.direction *= -1
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy
        self.check_collision(platforms)
        dist = abs(player.x - self.x)
        if dist < 120 and self.on_ground:
            self.attacking = True
            self.attack_timer += 1
            if self.attack_timer > 30:
                if dist < 50:
                    player.take_damage(self.damage)
                self.attack_timer = 0
        else:
            self.attacking = False
        if (player.x < self.x + self.width and
            player.x + player.width > self.x and
            player.y < self.y + self.height and
            player.y + player.height > self.y):
            player.take_damage(5)
    
    def draw(self, surface, camera_x):
        if sprite_knight:
            img = sprite_knight.copy()
            tint = pygame.Surface(img.get_size(), pygame.SRCALPHA)
            tint.fill((*self.color, 0))
            try:
                img.blit(tint, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
            except Exception:
                pass
            sw, sh = img.get_size()
            surface.blit(img, (self.x - camera_x - (sw-self.width)//2, self.y - (sh-self.height)//2))
        else:
            pygame.draw.rect(surface, self.color, (self.x - camera_x, self.y, self.width, self.height))
            pygame.draw.rect(surface, (50,50,150), (self.x - camera_x, self.y, self.width, 10))
            pygame.draw.rect(surface, (50,50,150), (self.x - camera_x, self.y + self.height - 15, self.width, 15))
            if self.attacking:
                weapon_length = 30
                weapon_x = self.x + (self.width if self.direction > 0 else -weapon_length)
                pygame.draw.rect(surface, DARK_GRAY, (weapon_x - camera_x, self.y + 15, weapon_length, 5))
        self.draw_health_bar(surface, camera_x)
    
    def die(self, particles):
        for _ in range(10):
            particles.append(Particle(self.x + self.width//2, self.y + self.height//2, GOLD))
        return 10

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.width = 24
        self.height = 36
        self.max_hp = 100
        self.hp = self.max_hp
        self.coins = 0
        self.on_ground = False
        self.facing_right = True
        self.jump_count = 0
        self.max_jumps = 2
        self.invulnerable = 0
        self.sacrifice_cooldown = 0
        self.checkpoint_x = x
        self.checkpoint_y = y
    
    def take_damage(self, amount):
        if self.invulnerable <= 0:
            self.hp -= amount
            self.invulnerable = 60
            if self.hp <= 0:
                play_sound('gameover', volume=0.8)
                self.die()
            return True
        return False
    
    def die(self):
        self.hp = 0
        return True
    
    def respawn(self, platforms):
        self.x = self.checkpoint_x
        self.y = self.checkpoint_y
        self.hp = self.max_hp
        self.vx = 0
        self.vy = 0
        return Platform(self.x, self.y + self.height, 40, 10, is_bridge=True, color=CRIMSON)
    
    def set_checkpoint(self, x, y):
        self.checkpoint_x = x
        self.checkpoint_y = y
    
    def update(self, keys, platforms, spikes, enemies, particles):
        if self.invulnerable > 0:
            self.invulnerable -= 1
        if self.sacrifice_cooldown > 0:
            self.sacrifice_cooldown -= 1
        self.vx = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vx = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vx = PLAYER_SPEED
            self.facing_right = True
        if (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]) and self.jump_count < self.max_jumps:
            self.vy = JUMP_FORCE
            self.jump_count += 1
            self.on_ground = False
        # Sacrifice (E)
        if keys[pygame.K_e] and self.sacrifice_cooldown <= 0:
            cost_hp = 10
            cost_coins = 5
            if self.coins >= cost_coins:
                self.coins -= cost_coins
                play_sound('sacrifice', volume=0.8)
                for _ in range(5):
                    particles.append(Particle(self.x + self.width//2, self.y + self.height//2, GOLD))
            else:
                if self.take_damage(cost_hp):
                    return None
                play_sound('sacrifice', volume=0.9)
                for _ in range(10):
                    particles.append(Particle(self.x + self.width//2, self.y + self.height//2, RED))
            self.sacrifice_cooldown = 20
            bridge_x = self.x + (30 if self.facing_right else -50)
            play_sound('bridge', volume=0.8)
            return Platform(bridge_x, self.y + 20, 40, 10, is_bridge=True)
        # Big sacrifice (Shift+E)
        if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) and keys[pygame.K_e] and self.sacrifice_cooldown <= 0:
            cost_hp = self.hp // 2
            cost_coins = self.coins // 2
            if self.coins >= 20:
                self.coins -= cost_coins
                play_sound('sacrifice', volume=0.9)
                for _ in range(15):
                    particles.append(Particle(self.x + self.width//2, self.y + self.height//2, GOLD))
            else:
                if self.take_damage(cost_hp):
                    return None
                play_sound('sacrifice', volume=1.0)
                for _ in range(20):
                    particles.append(Particle(self.x + self.width//2, self.y + self.height//2, RED))
            self.sacrifice_cooldown = 60
            platform_x = self.x + (40 if self.facing_right else -80)
            play_sound('bridge', volume=0.9)
            return Platform(platform_x, self.y, 80, 10, is_bridge=True)
        # gravity
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy
        # platform collisions
        self.on_ground = False
        for platform in platforms:
            if (self.x + self.width > platform.x and
                self.x < platform.x + platform.width and
                self.y + self.height > platform.y and
                self.y < platform.y + platform.height):
                if self.vy > 0:
                    self.y = platform.y - self.height
                    self.vy = 0
                    self.on_ground = True
                    self.jump_count = 0
                elif self.vy < 0:
                    self.y = platform.y + platform.height
                    self.vy = 0
        # spikes collisions
        for spike in spikes:
            spike.update(self)
        # enemy touch collisions
        for enemy in enemies:
            if (self.x < enemy.x + enemy.width and
                self.x + self.width > enemy.x and
                self.y < enemy.y + enemy.height and
                self.y + self.height > enemy.y):
                self.take_damage(enemy.damage)
        # bounds
        if self.x < 0:
            self.x = 0
        if self.y > SCREEN_HEIGHT:
            self.die()
        # regen small
        if self.on_ground and self.hp < self.max_hp and random.random() < 0.01:
            self.hp += 1
        return None
    
    def draw(self, surface, camera_x):
        if self.invulnerable > 0 and self.invulnerable % 10 < 5:
            color = (255, 255, 255)
        else:
            color = (220, 0, 0)  # bright red
        if sprite_player:
            img = sprite_player
            sw, sh = img.get_size()
            surface.blit(img, (self.x - camera_x - (sw-self.width)//2, self.y - (sh-self.height)//2))
        else:
            # Draw a wider, bright stick figure
            px = int(self.x - camera_x + self.width // 2)
            py = int(self.y + self.height // 2)
            head_radius = max(self.width // 3, 8)
            body_length = int(self.height * 0.6)
            arm_length = int(self.width * 1.2)
            leg_length = int(self.height * 0.7)
            thickness = 6
            # Head
            pygame.draw.circle(surface, color, (px, int(self.y + head_radius + 2)), head_radius)
            # Body
            pygame.draw.line(surface, color, (px, int(self.y + head_radius * 2)), (px, int(self.y + head_radius * 2 + body_length)), thickness)
            # Arms
            pygame.draw.line(surface, color, (px - arm_length // 2, int(self.y + head_radius * 2 + body_length // 4)), (px + arm_length // 2, int(self.y + head_radius * 2 + body_length // 4)), thickness)
            # Left leg
            pygame.draw.line(surface, color, (px, int(self.y + head_radius * 2 + body_length)), (px - arm_length // 2, int(self.y + head_radius * 2 + body_length + leg_length)), thickness)
            # Right leg
            pygame.draw.line(surface, color, (px, int(self.y + head_radius * 2 + body_length)), (px + arm_length // 2, int(self.y + head_radius * 2 + body_length + leg_length)), thickness)

class Door:
    def __init__(self, x, y, width, height, level_num):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.level_num = level_num
        self.open = False
        self.open_progress = 0
    
    def update(self, player):
        if (player.x < self.x + self.width and
            player.x + player.width > self.x and
            player.y < self.y + self.height and
            player.y + player.height > self.y):
            return self.level_num + 1
        return 0
    
    def draw(self, surface, camera_x):
        if sprite_door:
            surface.blit(sprite_door, (self.x - camera_x, self.y - (sprite_door.get_height() - self.height)))
        else:
            door_color = (100, 70, 40) if self.open else (70, 40, 20)
            pygame.draw.rect(surface, door_color, (self.x - camera_x, self.y, self.width, self.height))
            pygame.draw.rect(surface, (50,30,10), (self.x - camera_x + 5, self.y + 5, self.width - 10, self.height - 10))
            pygame.draw.rect(surface, GOLD, (self.x - camera_x + self.width//2 - 5, self.y + self.height//2 - 10, 10, 20))

# ===============================
# Game Manager
# ===============================
class Game:
    def __init__(self):
        self.player = Player(100, SCREEN_HEIGHT - 150)
        self.platforms = []
        self.spikes = []
        self.enemies = []
        self.coins = []
        self.particles = []
        self.door = None
        self.camera_x = 0
        self.level = 0
        self.game_state = "menu"
        self.message = ""
        self.message_timer = 0
        self.themes = {
            1: ("Easy", GREEN, 1.0),
            2: ("Medium", BLUE, 1.2),
            3: ("Hard", PURPLE, 1.4),
            4: ("Very Hard", ORANGE, 1.7),
            5: ("Nightmare", RED, 2.2)
        }
        self.load_level(1)
    
    def base_setup(self):
        self.platforms.clear()
        self.spikes.clear()
        self.enemies.clear()
        self.coins.clear()
        self.particles.clear()
        self.platforms.append(Platform(0, SCREEN_HEIGHT - 50, SCREEN_WIDTH * 4, 50))
    
    def load_level(self, level_num):
        self.level = level_num
        theme_name, theme_color, diff_mult = self.themes.get(level_num, ("Unknown", CRIMSON, 1.0))
        self.base_setup()
        self.player = Player(100, SCREEN_HEIGHT - 150)
        self.player.set_checkpoint(100, SCREEN_HEIGHT - 150)
        self.door = None
        self.message = ""
        self.message_timer = 0
        if level_num == 1:
            self.platforms.append(Platform(200, 450, 100, 20, color=theme_color))
            self.platforms.append(Platform(400, 400, 100, 20, color=theme_color))
            self.platforms.append(Platform(600, 350, 100, 20, color=theme_color))
            self.coins.append(Coin(250, 420)); self.coins.append(Coin(450, 370)); self.coins.append(Coin(650, 320))
            self.door = Door(800, 300, 40, 70, level_num)
            self.message = "Use WASD to move, SPACE to jump, E to sacrifice health for bridges"
            self.message_timer = 300
        elif level_num == 2:
            self.platforms.append(Platform(180, 480, 90, 20, color=theme_color))
            self.platforms.append(Platform(340, 430, 90, 20, color=theme_color))
            self.platforms.append(Platform(500, 380, 90, 20, color=theme_color))
            self.platforms.append(Platform(660, 430, 90, 20, color=theme_color))
            self.spikes.append(Spike(300, 500, 40, color=theme_color))
            self.spikes.append(Spike(600, 500, 40, color=theme_color))
            for i in range(5):
                self.coins.append(Coin(250 + i * 120, 420))
            self.enemies.append(Slime(400, 430, theme_color, diff_mult))
            self.enemies.append(Slime(720, 430, theme_color, diff_mult))
            self.door = Door(920, 380, 40, 70, level_num)
            self.message = "Collect coins to avoid spending health"
            self.message_timer = 300
        elif level_num == 3:
            for i in range(5):
                self.platforms.append(Platform(200 + i*100, 450 - i*40, 80, 20, color=theme_color))
            self.spikes.append(Spike(250, 500, 60, color=theme_color))
            self.spikes.append(Spike(450, 500, 60, color=theme_color))
            for i in range(5):
                self.coins.append(Coin(250 + i * 90, 420 - i * 40))
            self.enemies.append(Slime(350, 380, theme_color, diff_mult))
            self.enemies.append(Slime(550, 280, theme_color, diff_mult))
            self.enemies.append(Knight(700, 420, theme_color, diff_mult))
            self.door = Door(760, 200, 40, 70, level_num)
            self.message = "Use SHIFT+E for bigger sacrifices. Plan your route carefully!"
            self.message_timer = 300
        elif level_num == 4:
            positions = [250, 400, 560, 720]
            for i, px in enumerate(positions):
                self.platforms.append(Platform(px, 420 - i*10, 100, 20, color=theme_color))
                self.enemies.append(Slime(px + 20, 380, theme_color, diff_mult))
            self.enemies.append(Knight(520, 360, theme_color, diff_mult))
            self.spikes.append(Spike(340, 500, 80, color=theme_color))
            for i in range(6):
                self.coins.append(Coin(220 + i * 120, 380))
            self.door = Door(980, 340, 40, 70, level_num)
            self.message = "Enemies are tougher now. Use bridges wisely."
            self.message_timer = 300
        elif level_num == 5:
            for i in range(8):
                self.platforms.append(Platform(200 + (i % 2) * 120, 500 - i*60, 100, 20, color=theme_color))
                if i % 2 == 0:
                    self.enemies.append(Slime(220 + (i%2)*120, 460 - i*60, theme_color, diff_mult))
                else:
                    self.enemies.append(Knight(320 + (i%2)*120, 460 - i*60, theme_color, diff_mult))
            for i in range(10):
                self.coins.append(Coin(220 + i * 60, 460 - (i%5)*40))
            self.spikes.append(Spike(400, 520, 100, color=theme_color))
            self.door = Door(900, 60, 40, 70, level_num)
            self.message = "Nightmare mode. Good luck."
            self.message_timer = 400
        else:
            self.platforms.append(Platform(250, 420, 120, 20, color=theme_color))
            self.door = Door(600, 360, 40, 70, level_num)
            self.message = "Extra level"
            self.message_timer = 300
    
    def update(self):
        keys = pygame.key.get_pressed()
        if self.game_state == "playing":
            # camera follow
            self.camera_x = int(self.player.x - SCREEN_WIDTH // 2)
            if self.camera_x < 0:
                self.camera_x = 0
            new_bridge = self.player.update(keys, self.platforms, self.spikes, self.enemies, self.particles)
            if new_bridge:
                _, theme_color, _ = self.themes.get(self.level, ("", CRIMSON, 1.0))
                new_bridge.color = theme_color
                self.platforms.append(new_bridge)
            # death
            if self.player.hp <= 0:
                echo = self.player.respawn(self.platforms)
                if echo:
                    echo.color = CRIMSON
                    self.platforms.append(echo)
                self.player.hp = self.player.max_hp
            # update platforms
            self.platforms = [p for p in self.platforms if not p.update()]
            # coins
            for coin in self.coins:
                coin.update(self.player, self.particles)
            self.coins = [c for c in self.coins if not c.collected]
            # enemies
            for enemy in list(self.enemies):
                enemy.update(self.player, self.platforms, self.particles)
                if enemy.health <= 0:
                    coins_gained = enemy.die(self.particles)
                    self.player.coins += coins_gained
                    if enemy in self.enemies:
                        self.enemies.remove(enemy)
            # particles
            self.particles = [p for p in self.particles if not p.update()]
            # door check
            if self.door:
                next_level = self.door.update(self.player)
                if next_level > 0:
                    play_sound('door', volume=0.7)
                    play_sound('clear', volume=0.9)
                    max_level = max(self.themes.keys())
                    if next_level <= max_level:
                        self.load_level(next_level)
                    else:
                        self.game_state = "game_over"
                        self.message = "You escaped the dungeon! Thanks for playing."
                        self.message_timer = 300
            # message timer
            if self.message_timer > 0:
                self.message_timer -= 1
    
    def draw(self):
        screen.fill(DARK_PURPLE)
        for x in range(0, SCREEN_WIDTH * 2, 40):
            for y in range(0, SCREEN_HEIGHT, 40):
                if (x // 40 + y // 40) % 2 == 0:
                    pygame.draw.rect(screen, (25, 15, 35), (x - self.camera_x % 80, y, 40, 40))
        if self.game_state == "playing":
            for platform in self.platforms:
                platform.draw(screen, self.camera_x)
            for spike in self.spikes:
                spike.draw(screen, self.camera_x)
            for coin in self.coins:
                coin.draw(screen, self.camera_x)
            for enemy in self.enemies:
                enemy.draw(screen, self.camera_x)
            for particle in self.particles:
                particle.draw(screen, self.camera_x)
            if self.door:
                self.door.draw(screen, self.camera_x)
            self.player.draw(screen, self.camera_x)
            # UI
            pygame.draw.rect(screen, DARK_RED, (20, 20, 204, 24))
            pygame.draw.rect(screen, RED, (22, 22, max(0, min(200, int(self.player.hp * 2))), 20))
            health_text = font_small.render(f"HP: {self.player.hp}", True, WHITE)
            screen.blit(health_text, (25, 25))
            coin_text = font_small.render(f"Coins: {self.player.coins}", True, GOLD)
            screen.blit(coin_text, (20, 50))
            level_text = font_small.render(f"Level: {self.level}", True, WHITE)
            screen.blit(level_text, (SCREEN_WIDTH - 120, 20))
            theme_name, theme_color, _ = self.themes.get(self.level, ("Unknown", CRIMSON, 1.0))
            diff_text = font_small.render(f"Difficulty: {theme_name}", True, WHITE)
            screen.blit(diff_text, (SCREEN_WIDTH - 220, 50))
            pygame.draw.rect(screen, theme_color, (SCREEN_WIDTH - 90, 44, 16, 16))
            if self.message_timer > 0:
                msg_surface = font_medium.render(self.message, True, WHITE)
                msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH//2, 50))
                screen.blit(msg_surface, msg_rect)
        elif self.game_state == "menu":
            title = font_large.render("Blood Bridges", True, CRIMSON)
            subtitle = font_medium.render("Echoes of the Forsaken", True, WHITE)
            screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 160)))
            screen.blit(subtitle, subtitle.get_rect(center=(SCREEN_WIDTH//2, 210)))
            play_rect = pygame.Rect(SCREEN_WIDTH//2 - 140, SCREEN_HEIGHT//2 - 40, 280, 80)
            mouse_pos = pygame.mouse.get_pos()
            hovered = play_rect.collidepoint(mouse_pos)
            pygame.draw.rect(screen, (200,50,50) if hovered else (150, 30, 30), play_rect, border_radius=8)
            play_text = font_large.render("PLAY", True, WHITE)
            screen.blit(play_text, play_text.get_rect(center=play_rect.center))
            y = SCREEN_HEIGHT - 160
            screen.blit(font_small.render("Level colors & difficulty:", True, WHITE), (40, y))
            x = 240
            for lv in sorted(self.themes.keys()):
                name, col, _ = self.themes[lv]
                pygame.draw.rect(screen, col, (x, y-8, 30, 20))
                screen.blit(font_small.render(f" L{lv} {name}", True, WHITE), (x+38, y-8))
                x += 130
            screen.blit(font_small.render("Controls: WASD / Arrows - Move, SPACE - Jump, E - Sacrifice, SHIFT+E - Big Sacrifice", True, WHITE), (40, SCREEN_HEIGHT - 40))
        elif self.game_state == "game_over":
            over = font_large.render("You Escaped!", True, GOLD)
            screen.blit(over, over.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 40)))
            screen.blit(font_small.render("Press R to restart", True, WHITE), (SCREEN_WIDTH//2 - 60, SCREEN_HEIGHT//2 + 20))

# ===============================
# Main Loop
# ===============================
def main():
    game = Game()
    running = True
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game.game_state == "menu":
                    mx, my = event.pos
                    play_rect = pygame.Rect(SCREEN_WIDTH//2 - 140, SCREEN_HEIGHT//2 - 40, 280, 80)
                    if play_rect.collidepoint((mx, my)):
                        game.game_state = "playing"
                        game.load_level(1)
            if event.type == pygame.KEYDOWN:
                # quick level skip for testing
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                    if game.game_state != "menu":
                        try:
                            target = int(event.unicode)
                            if target in game.themes:
                                game.load_level(target)
                        except Exception:
                            pass
                if event.key == pygame.K_ESCAPE:
                    if game.game_state == "playing":
                        game.game_state = "menu"
                    else:
                        game.game_state = "playing"
                if event.key == pygame.K_r and game.game_state == "game_over":
                    game.__init__()
        game.update()
        game.draw()
        pygame.display.flip()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
