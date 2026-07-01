import pygame
import random

pygame.init()

# Screen
WIDTH = 1000
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python Fighting Game")

# Colors
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
PLAYER_BLUE = (40, 170, 255)
ENEMY_RED = (200, 40, 40)
SHADOW = (18, 18, 20)
ARENA_DARK = (22, 24, 36)
ARENA_LIGHT = (45, 50, 70)
BORDER = (120, 130, 160)
HEALTH_GREEN = (55, 205, 100)
HEALTH_YELLOW = (255, 215, 35)
HEALTH_RED = (220, 50, 50)
LIGHT_GLOW = (180, 220, 255)

# FPS
clock = pygame.time.Clock()
FPS = 60

# Fonts
title_font = pygame.font.SysFont("Arial", 42, bold=True)
font = pygame.font.SysFont("Arial", 28)
small_font = pygame.font.SysFont("Arial", 20)

# Combat settings
PLAYER_SPEED = 5
PLAYER_WIDTH = 56
PLAYER_HEIGHT = 120
ATTACK_DURATION = 14
ATTACK_COOLDOWN = 35
ENEMY_SPEED = 3
ENEMY_ATTACK_RANGE = 70
ENEMY_COUNT = 2


def clamp(value, min_value, max_value):
    return max(min_value, min(max_value, value))


def draw_background(surface):
    surface.fill(ARENA_DARK)
    for y in range(0, HEIGHT, 30):
        color = (ARENA_DARK[0] + (y // 30) * 2, ARENA_DARK[1] + (y // 30) * 2, ARENA_DARK[2] + (y // 30) * 3)
        pygame.draw.rect(surface, color, (0, y, WIDTH, 30))
    pygame.draw.rect(surface, ARENA_LIGHT, (0, 500, WIDTH, 100))
    pygame.draw.line(surface, BORDER, (0, 500), (WIDTH, 500), 5)

    for x in range(0, WIDTH, 90):
        pygame.draw.line(surface, (90, 100, 140), (x, 520), (x + 30, 580), 2)

    for x in range(100, WIDTH, 200):
        pygame.draw.circle(surface, LIGHT_GLOW, (x, 520), 16, 2)


class Fighter:
    def __init__(self, x, y, width, height, color, name):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.name = name
        self.health = 100
        self.max_health = 100
        self.attacking = False
        self.attack_timer = 0
        self.cooldown = 0
        self.attack_hit = False
        self.facing_right = True

    @property
    def attack_box(self):
        if self.facing_right:
            return pygame.Rect(self.rect.right, self.rect.y + 30, 70, 40)
        return pygame.Rect(self.rect.left - 70, self.rect.y + 30, 70, 40)

    def start_attack(self):
        self.attacking = True
        self.attack_timer = ATTACK_DURATION
        self.cooldown = ATTACK_COOLDOWN
        self.attack_hit = False

    def update_attack(self):
        if self.attacking:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.attacking = False
        if self.cooldown > 0:
            self.cooldown -= 1

    def draw(self, surface):
        shadow_rect = pygame.Rect(self.rect.x + 10, self.rect.bottom - 10, self.rect.width - 10, 16)
        pygame.draw.ellipse(surface, SHADOW, shadow_rect)

        body_color = self.color
        highlight = tuple(clamp(c + 35, 0, 255) for c in body_color)

        body = pygame.Rect(self.rect.x, self.rect.y + 30, self.rect.width, self.rect.height - 30)
        pygame.draw.rect(surface, body_color, body, border_radius=16)
        pygame.draw.rect(surface, highlight, (body.x + 8, body.y + 6, body.width - 16, body.height - 8), border_radius=12)

        head = pygame.Rect(self.rect.x + 10, self.rect.y, self.rect.width - 20, 50)
        pygame.draw.ellipse(surface, body_color, head)
        pygame.draw.ellipse(surface, highlight, head.inflate(-10, -14))

        leg_color = tuple(clamp(c - 20, 0, 255) for c in body_color)
        pygame.draw.rect(surface, leg_color, (self.rect.x + 8, self.rect.y + self.rect.height - 18, 14, 18), border_radius=6)
        pygame.draw.rect(surface, leg_color, (self.rect.right - 22, self.rect.y + self.rect.height - 18, 14, 18), border_radius=6)

        arm_x = self.rect.x - 8 if not self.facing_right else self.rect.right - 6
        arm_width = 16
        arm = pygame.Rect(arm_x, self.rect.y + 40, arm_width, 40)
        pygame.draw.rect(surface, leg_color, arm, border_radius=10)

        if self.attacking:
            attack = self.attack_box
            pygame.draw.rect(surface, LIGHT_GLOW, attack, border_radius=12)
            glow = pygame.Surface((attack.width, attack.height), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (255, 255, 130, 120), (0, 0, attack.width, attack.height))
            surface.blit(glow, attack.topleft)

        name_text = small_font.render(self.name, True, WHITE)
        surface.blit(name_text, (self.rect.x, self.rect.y - 24))

    def draw_health_bar(self, surface, x, y, width=240, height=24):
        ratio = self.health / self.max_health
        inner_width = int(width * ratio)
        color = HEALTH_GREEN if ratio > 0.6 else HEALTH_YELLOW if ratio > 0.3 else HEALTH_RED
        pygame.draw.rect(surface, (20, 20, 30), (x, y, width, height), border_radius=12)
        pygame.draw.rect(surface, color, (x + 3, y + 3, max(inner_width - 6, 0), height - 6), border_radius=10)
        pygame.draw.rect(surface, WHITE, (x, y, width, height), 2, border_radius=12)
        health_text = small_font.render(f"{self.name} {self.health} / {self.max_health}", True, WHITE)
        surface.blit(health_text, (x + 10, y + 2))


class Enemy(Fighter):
    def __init__(self, x, y, name):
        super().__init__(x, y, PLAYER_WIDTH, PLAYER_HEIGHT, ENEMY_RED, name)

    def ai_update(self, player):
        if self.health <= 0:
            return
        distance = player.rect.centerx - self.rect.centerx
        self.facing_right = distance > 0

        if abs(distance) > ENEMY_ATTACK_RANGE + 10 and not self.attacking:
            move_direction = 1 if distance > 0 else -1
            self.rect.x += move_direction * ENEMY_SPEED
        elif self.cooldown == 0 and not self.attacking:
            self.start_attack()

        self.rect.x = clamp(self.rect.x, 0, WIDTH - self.rect.width)


def draw_top_ui(surface, player, enemies):
    title = title_font.render("Arena: Pulse Strike", True, WHITE)
    surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))
    player.draw_health_bar(surface, 40, 50)
    enemies[0].draw_health_bar(surface, WIDTH - 280, 50)
    if len(enemies) > 1:
        enemy_label = small_font.render("Enemies remaining:", True, WHITE)
        surface.blit(enemy_label, (WIDTH - 280, 90))
        for i, e in enumerate(enemies, start=1):
            text = small_font.render(f"{e.name}: {e.health}", True, WHITE)
            surface.blit(text, (WIDTH - 280, 90 + i * 24))


player = Fighter(180, 400, PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_BLUE, "Player")
enemies = [Enemy(650 + i * 120, 400, f"Enemy {i + 1}") for i in range(ENEMY_COUNT)]

running = True
winner = None

while running:
    clock.tick(FPS)
    draw_background(screen)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    if keys[pygame.K_a]:
        player.rect.x -= PLAYER_SPEED
        player.facing_right = False
    if keys[pygame.K_d]:
        player.rect.x += PLAYER_SPEED
        player.facing_right = True
    if keys[pygame.K_w]:
        player.rect.y -= PLAYER_SPEED
    if keys[pygame.K_s]:
        player.rect.y += PLAYER_SPEED

    player.rect.x = clamp(player.rect.x, 0, WIDTH - player.rect.width)
    player.rect.y = clamp(player.rect.y, 180, 420)

    if keys[pygame.K_SPACE] and player.cooldown == 0 and not player.attacking:
        player.start_attack()

    player.update_attack()

    for enemy in enemies:
        enemy.ai_update(player)
        enemy.update_attack()

    if player.attacking and not player.attack_hit:
        for enemy in enemies:
            if enemy.health > 0 and player.attack_box.colliderect(enemy.rect):
                enemy.health = max(0, enemy.health - 18)
                player.attack_hit = True

    for enemy in enemies:
        if enemy.attacking and not enemy.attack_hit and enemy.attack_box.colliderect(player.rect):
            player.health = max(0, player.health - 14)
            enemy.attack_hit = True

    draw_top_ui(screen, player, enemies)
    player.draw(screen)
    for enemy in enemies:
        if enemy.health > 0:
            enemy.draw(screen)
        else:
            down_text = small_font.render("Knocked Out", True, HEALTH_RED)
            screen.blit(down_text, (enemy.rect.x, enemy.rect.y + enemy.rect.height // 2))

    instructions = small_font.render("Move: WASD   Attack: SPACE", True, WHITE)
    screen.blit(instructions, (40, HEIGHT - 34))

    if player.health <= 0:
        winner = "DEFEND FAILED"
    elif all(enemy.health <= 0 for enemy in enemies):
        winner = "VICTORY! All enemies defeated"

    if winner:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))
        win_text = title_font.render(winner, True, WHITE)
        screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 30))
        pygame.display.update()
        pygame.time.delay(2500)
        running = False

    pygame.display.update()

pygame.quit()
