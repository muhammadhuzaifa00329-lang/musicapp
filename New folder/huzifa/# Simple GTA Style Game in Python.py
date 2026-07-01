import pygame
import random

pygame.init()

# Screen
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mini GTA Style Game")

# Colors
GREEN = (50, 150, 50)
GRAY = (80, 80, 80)
BLUE = (0, 100, 255)
RED = (255, 50, 50)
WHITE = (255, 255, 255)

clock = pygame.time.Clock()

# Player
player = pygame.Rect(500, 350, 40, 60)
player_speed = 5

# Enemy cars
enemies = []

for i in range(5):
    enemies.append(
        pygame.Rect(
            random.randint(100, 900),
            random.randint(100, 600),
            40,
            60
        )
    )

font = pygame.font.SysFont(None, 40)
score = 0

running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    if keys[pygame.K_w]:
        player.y -= player_speed
    if keys[pygame.K_s]:
        player.y += player_speed
    if keys[pygame.K_a]:
        player.x -= player_speed
    if keys[pygame.K_d]:
        player.x += player_speed

    # Boundaries
    player.x = max(0, min(WIDTH - player.width, player.x))
    player.y = max(0, min(HEIGHT - player.height, player.y))

    # Move enemy cars
    for enemy in enemies:
        enemy.y += random.choice([-2, -1, 0, 1, 2])

        if enemy.y < 0:
            enemy.y = HEIGHT
        if enemy.y > HEIGHT:
            enemy.y = 0

        if player.colliderect(enemy):
            score += 1
            enemy.x = random.randint(100, 900)
            enemy.y = random.randint(100, 600)

    # Draw city
    screen.fill(GREEN)

    pygame.draw.rect(screen, GRAY, (200, 0, 120, HEIGHT))
    pygame.draw.rect(screen, GRAY, (600, 0, 120, HEIGHT))
    pygame.draw.rect(screen, GRAY, (0, 250, WIDTH, 120))

    # Player car
    pygame.draw.rect(screen, BLUE, player)

    # Enemy cars
    for enemy in enemies:
        pygame.draw.rect(screen, RED, enemy)

    text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(text, (20, 20))

    pygame.display.flip()

pygame.quit()