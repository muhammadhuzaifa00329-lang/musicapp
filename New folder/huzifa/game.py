import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Window settings
WIDTH = 700
HEIGHT = 700
GRID_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Huzaifa Snake Game")

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 180, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)

# Clock
clock = pygame.time.Clock()
FPS = 10

# Fonts
font = pygame.font.SysFont("Arial", 30)
big_font = pygame.font.SysFont("Arial", 50)

# Snake
snake = [(100, 100)]
snake_direction = "RIGHT"

# Food
food_x = random.randrange(0, WIDTH, GRID_SIZE)
food_y = random.randrange(0, HEIGHT, GRID_SIZE)

# Score
score = 0


def draw_text(text, font_type, color, x, y):
    text_surface = font_type.render(text, True, color)
    screen.blit(text_surface, (x, y))


def create_food():
    global food_x, food_y

    while True:
        food_x = random.randrange(0, WIDTH, GRID_SIZE)
        food_y = random.randrange(0, HEIGHT, GRID_SIZE)

        if (food_x, food_y) not in snake:
            break


def move_snake():
    global score

    head_x, head_y = snake[0]

    if snake_direction == "UP":
        head_y -= GRID_SIZE

    elif snake_direction == "DOWN":
        head_y += GRID_SIZE

    elif snake_direction == "LEFT":
        head_x -= GRID_SIZE

    elif snake_direction == "RIGHT":
        head_x += GRID_SIZE

    new_head = (head_x, head_y)

    # Wall collision
    if (
        head_x < 0 or
        head_x >= WIDTH or
        head_y < 0 or
        head_y >= HEIGHT
    ):
        game_over()

    # Self collision
    if new_head in snake:
        game_over()

    snake.insert(0, new_head)

    # Food collision
    if head_x == food_x and head_y == food_y:
        score += 1
        create_food()
    else:
        snake.pop()


def game_over():
    screen.fill(BLACK)

    draw_text("GAME OVER", big_font, RED, 180, 250)
    draw_text(f"Final Score: {score}", font, WHITE, 250, 330)
    draw_text("Made by Huzaifa", font, YELLOW, 220, 380)

    pygame.display.update()

    pygame.time.delay(4000)

    pygame.quit()
    sys.exit()


# Main game loop
running = True

while running:

    clock.tick(FPS)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP and snake_direction != "DOWN":
                snake_direction = "UP"

            elif event.key == pygame.K_DOWN and snake_direction != "UP":
                snake_direction = "DOWN"

            elif event.key == pygame.K_LEFT and snake_direction != "RIGHT":
                snake_direction = "LEFT"

            elif event.key == pygame.K_RIGHT and snake_direction != "LEFT":
                snake_direction = "RIGHT"

    move_snake()

    # Draw background
    screen.fill(BLACK)

    # Draw snake
    for segment in snake:
        pygame.draw.rect(
            screen,
            GREEN,
            (segment[0], segment[1], GRID_SIZE, GRID_SIZE)
        )

        pygame.draw.rect(
            screen,
            DARK_GREEN,
            (segment[0], segment[1], GRID_SIZE, GRID_SIZE),
            2
        )

    # Draw food
    pygame.draw.rect(
        screen,
        RED,
        (food_x, food_y, GRID_SIZE, GRID_SIZE)
    )

    # Draw title
    draw_text("Huzaifa Snake Game", font, YELLOW, 180, 10)

    # Draw score
    draw_text(f"Score: {score}", font, WHITE, 10, 10)

    pygame.display.update()

pygame.quit()