# Read [](file:///c%3A/Users/Smart%20Computer/Desktop/%20rider)

Ran terminal command: cd "c:\Users\Smart Computer\Desktop\ rider"; python _rider.py

The  rider game is now running! The game window should be open, and you can control the blue  using the left and right arrow keys to avoid the red enemy s. Your score increases each time an enemy passes you, and the game ends if you collide with one.

If you need to stop the game, you can close the game window or use Ctrl+C in the terminal. Let me know if you encounter any issues!e Rider Game in Python (Pygame)

```python
import pygame
import rando

# Initialize pygame

pygame.init()

# Screen settings
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(" Rider Game - Huzaifa")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
GREEN = (0, 200, 0)
GRAY = (100, 100, 100)
YELLOW = (255, 255, 0)

# Clock
clock = pygame.time.Clock()
FPS = 60

# Road settings
road_x = 200
road_width = 400
line_y = 0

#  settings
_width = 50
_height = 90
_x = WIDTH // 2 - _width // 2
_y = HEIGHT - 120
_speed = 7

# Enemy settings
enemy_width = 50
enemy_height = 90
enemy_x = random.randint(road_x + 20, road_x + road_width - enemy_width - 20)
enemy_y = -100
enemy_speed = 6

# Score
score = 0
font = pygame.font.SysFont(None, 40)

# Game loop
running = True
while running:
    clock.tick(FPS)
    screen.fill(GREEN)

    # Draw road
    pygame.draw.rect(screen, GRAY, (road_x, 0, road_width, HEIGHT))

    # Road lines animation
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
    if keys[pygame.K_LEFT] and _x > road_x + 10:
        _x -= _speed
    if keys[pygame.K_RIGHT] and _x < road_x + road_width - _width - 10:
        _x += _speed

    # Enemy movement
    enemy_y += enemy_speed

    if enemy_y > HEIGHT:
        enemy_y = -100
        enemy_x = random.randint(road_x + 20, road_x + road_width - enemy_width - 20)
        score += 1
        enemy_speed += 0.2

    # Draw 
    pygame.draw.rect(screen, BLUE, (_x, _y, _width, _height), border_radius=10)
    pygame.draw.circle(screen, BLACK, (_x + 10, _y + 80), 10)
    pygame.draw.circle(screen, BLACK, (_x + 40, _y + 80), 10)

    # Draw enemy
    pygame.draw.rect(screen, RED, (enemy_x, enemy_y, enemy_width, enemy_height), border_radius=10)
    pygame.draw.circle(screen, BLACK, (enemy_x + 10, enemy_y + 80), 10)
    pygame.draw.circle(screen, BLACK, (enemy_x + 40, enemy_y + 80), 10)

    # Collision detection
    _rect = pygame.Rect(_x, _y, _width, _height)
    enemy_rect = pygame.Rect(enemy_x, enemy_y, enemy_width, enemy_height)

    if _rect.colliderect(enemy_rect):
        game_over_text = font.render("GAME OVER", True, YELLOW)
        screen.blit(game_over_text, (WIDTH // 2 - 100, HEIGHT // 2))
        pygame.display.update()
        pygame.time.delay(3000)
        running = False

    # Score display
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (20, 20))

    pygame.display.update()

pygame.quit()
```

## How to Run

1. Install Python
2. Install pygame:

```bash
pip install pygame
```

3. Save the code as:

```bash
_rider.py
```

4. Run the game:

```bash
python _rider.py
```

## Controls

* Left Arrow → Move Left
* Right Arrow → Move Right
