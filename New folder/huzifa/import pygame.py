import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen settings
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Real Car Racing Game - Huzaifa")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)

# Clock and FPS
clock = pygame.time.Clock()
FPS = 60

# Road settings
road_width = 400
road_x = (WIDTH - road_width) // 2
line_y = 0

# Player car
car_width = 50
car_height = 90
car_x = WIDTH // 2 - car_width // 2
car_y = HEIGHT - 120
car_speed = 7

# Enemy cars
enemy_width = 50
enemy_height = 90
enemy_speed = 6
enemies = []

# Score
score = 0
font = pygame.font.SysFont("Arial", 30)

# Create enemy
def create_enemy():
    x = random.randint(road_x + 20, road_x + road_width - enemy_width - 20)
    y = -enemy_height
    return pygame.Rect(x, y, enemy_width, enemy_height)

# Draw player car
def draw_car(x, y, color):
    pygame.draw.rect(screen, color, (x, y, car_width, car_height), border_radius=10)
    pygame.draw.rect(screen, BLACK, (x + 5, y + 10, 40, 20), border_radius=5)
    pygame.draw.rect(screen, BLACK, (x + 5, y + 60, 40, 20), border_radius=5)

# Game loop
running = True

# Add first enemy
enemies.append(create_enemy())

while running:
    clock.tick(FPS)

    # Background
    screen.fill((0, 150, 0))  # Grass

    # Road
    pygame.draw.rect(screen, GRAY, (road_x, 0, road_width, HEIGHT))

    # Road lines
    line_y += 10
    if line_y > HEIGHT:
        line_y = 0

    for i in range(0, HEIGHT, 60):
        pygame.draw.rect(screen, WHITE, (WIDTH // 2 - 5, i + line_y, 10, 40))

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Controls
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT] and car_x > road_x + 10:
        car_x -= car_speed

    if keys[pygame.K_RIGHT] and car_x < road_x + road_width - car_width - 10:
        car_x += car_speed

    # Draw player
    player_rect = pygame.Rect(car_x, car_y, car_width, car_height)
    draw_car(car_x, car_y, BLUE)

    # Enemy movement
    for enemy in enemies[:]:
        enemy.y += enemy_speed

        draw_car(enemy.x, enemy.y, RED)

        # Collision
        if player_rect.colliderect(enemy):
            game_over_text = font.render("GAME OVER!", True, YELLOW)
            screen.blit(game_over_text, (WIDTH // 2 - 100, HEIGHT // 2))
            pygame.display.update()
            pygame.time.delay(3000)
            pygame.quit()
            sys.exit()

        # Remove enemy and increase score
        if enemy.y > HEIGHT:
            enemies.remove(enemy)
            enemies.append(create_enemy())
            score += 1

    # Add more enemies
    if len(enemies) < 3 and random.randint(1, 100) < 2:
        enemies.append(create_enemy())

    # Score display
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (20, 20))

    pygame.display.update()

pygame.quit()