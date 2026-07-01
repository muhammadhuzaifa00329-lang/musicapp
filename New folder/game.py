import pygame
import random
import json
import os
from enum import Enum
from typing import List, Tuple
import math

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
GRID_SIZE = 20
GAME_AREA_WIDTH = 600
GAME_AREA_HEIGHT = 600
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (34, 177, 76)
DARK_GREEN = (25, 135, 58)
RED = (220, 53, 69)
GOLD = (255, 215, 0)
LIGHT_GRAY = (240, 240, 240)
DARK_GRAY = (50, 50, 50)
CYAN = (0, 188, 212)
BLUE = (33, 150, 243)
PURPLE = (156, 39, 176)
ORANGE = (255, 152, 0)


class GameState(Enum):
    MENU = 1
    GAME = 2
    PAUSE = 3
    GAME_OVER = 4
    HIGH_SCORES = 5
    SETTINGS = 6


class Particle:
    """Animated particle for visual effects"""

    def __init__(self, x: float, y: float, vx: float, vy: float,
                 color: Tuple, lifetime: float):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = 5

    def update(self, dt: float):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt

    def draw(self, surface):
        alpha = max(
            0,
            min(255, int(255 * (self.lifetime / self.max_lifetime)))
        )

        color = tuple(
            max(0, min(255, int(c * (alpha / 255))))
            for c in self.color
        )

        pygame.draw.circle(
            surface,
            color,
            (int(self.x), int(self.y)),
            self.size
        )

    def is_alive(self) -> bool:
        return self.lifetime > 0


class Snake:
    """Snake class"""

    def __init__(self, x: int, y: int):
        self.body = [
            (x, y),
            (x - GRID_SIZE, y),
            (x - 2 * GRID_SIZE, y)
        ]

        self.direction = (GRID_SIZE, 0)
        self.next_direction = (GRID_SIZE, 0)

    def update(self):
        self.direction = self.next_direction

        new_head = (
            self.body[0][0] + self.direction[0],
            self.body[0][1] + self.direction[1]
        )

        self.body.insert(0, new_head)
        self.body.pop()

    def grow(self):
        self.body.append(self.body[-1])

    def set_direction(self, direction: Tuple[int, int]):
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.next_direction = direction

    def check_collision(self) -> bool:
        return self.body[0] in self.body[1:]

    def check_bounds(self, width: int, height: int) -> bool:
        x, y = self.body[0]

        return (
            x < 0 or
            x >= width or
            y < 0 or
            y >= height
        )

    def draw(self, surface, offset_x: int, offset_y: int):
        for i, (x, y) in enumerate(self.body):

            if i == 0:
                pygame.draw.rect(
                    surface,
                    CYAN,
                    (offset_x + x, offset_y + y,
                     GRID_SIZE - 2, GRID_SIZE - 2)
                )

                pygame.draw.rect(
                    surface,
                    WHITE,
                    (offset_x + x, offset_y + y,
                     GRID_SIZE - 2, GRID_SIZE - 2),
                    2
                )

            else:
                color = GREEN if i % 2 == 0 else DARK_GREEN

                pygame.draw.rect(
                    surface,
                    color,
                    (offset_x + x, offset_y + y,
                     GRID_SIZE - 2, GRID_SIZE - 2)
                )

                pygame.draw.rect(
                    surface,
                    WHITE,
                    (offset_x + x, offset_y + y,
                     GRID_SIZE - 2, GRID_SIZE - 2),
                    1
                )


class Food:
    """Food class"""

    def __init__(self, width: int, height: int,
                 snake_body: List[Tuple] = None):

        valid_position = False

        while not valid_position:

            self.x = random.randint(
                0,
                (width - GRID_SIZE) // GRID_SIZE
            ) * GRID_SIZE

            self.y = random.randint(
                0,
                (height - GRID_SIZE) // GRID_SIZE
            ) * GRID_SIZE

            if snake_body is None or (self.x, self.y) not in snake_body:
                valid_position = True

        self.animation_time = 0

    def update(self, dt: float):
        self.animation_time += dt

    def draw(self, surface, offset_x: int, offset_y: int):

        scale = 1 + 0.3 * math.sin(self.animation_time * 5)

        size = int((GRID_SIZE - 4) * scale)

        rect = pygame.Rect(
            offset_x + self.x + (GRID_SIZE - size) // 2,
            offset_y + self.y + (GRID_SIZE - size) // 2,
            size,
            size
        )

        pygame.draw.rect(surface, GOLD, rect)
        pygame.draw.rect(surface, ORANGE, rect, 2)


class Game:
    """Main Game"""

    def __init__(self):

        self.state = GameState.MENU

        self.display = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        pygame.display.set_caption("Huzifa Games - Snake")

        self.clock = pygame.time.Clock()

        self.font_large = pygame.font.Font(None, 60)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        self.font_tiny = pygame.font.Font(None, 18)

        self.particles: List[Particle] = []

        self.sound_enabled = True

        self.load_high_scores()
        self.reset_game()

    def reset_game(self):

        self.snake = Snake(
            GAME_AREA_WIDTH // 2,
            GAME_AREA_HEIGHT // 2
        )

        self.food = Food(
            GAME_AREA_WIDTH,
            GAME_AREA_HEIGHT,
            self.snake.body
        )

        self.score = 0
        self.level = 1
        self.game_time = 0

    def load_high_scores(self):

        self.high_scores = []

        if os.path.exists("high_scores.json"):

            try:
                with open("high_scores.json", "r") as f:
                    self.high_scores = json.load(f)

            except:
                self.high_scores = []

        self.high_scores.sort(reverse=True)
        self.high_scores = self.high_scores[:10]

    def save_high_scores(self):

        with open("high_scores.json", "w") as f:
            json.dump(self.high_scores, f)

    def create_particles(self, x: float, y: float, count: int = 10):

        for _ in range(count):

            angle = random.random() * 2 * math.pi
            speed = random.uniform(100, 300)

            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed

            # FIXED RGB VALUES
            r = max(0, min(255, GOLD[0] + random.randint(-50, 50)))
            g = max(0, min(255, GOLD[1] + random.randint(-50, 50)))
            b = 0

            color = (r, g, b)

            self.particles.append(
                Particle(x, y, vx, vy, color, 0.5)
            )

    def update_game(self, dt: float):

        if self.state != GameState.GAME:
            return

        self.game_time += dt

        self.snake.update()
        self.food.update(dt)

        # Update particles
        for particle in self.particles[:]:

            particle.update(dt)

            if not particle.is_alive():
                self.particles.remove(particle)

        # Food collision
        if self.snake.body[0] == (self.food.x, self.food.y):

            self.score += 10 * self.level
            self.level = 1 + self.score // 100

            self.snake.grow()

            self.create_particles(
                self.food.x + GRID_SIZE // 2,
                self.food.y + GRID_SIZE // 2,
                15
            )

            self.food = Food(
                GAME_AREA_WIDTH,
                GAME_AREA_HEIGHT,
                self.snake.body
            )

        # Check collisions
        if (
            self.snake.check_collision()
            or
            self.snake.check_bounds(
                GAME_AREA_WIDTH,
                GAME_AREA_HEIGHT
            )
        ):
            self.end_game()

    def end_game(self):

        self.state = GameState.GAME_OVER

        self.high_scores.append(self.score)
        self.high_scores = sorted(
            self.high_scores,
            reverse=True
        )[:10]

        self.save_high_scores()

    def start_game(self):

        self.reset_game()
        self.state = GameState.GAME

    def show_menu(self):

        self.state = GameState.MENU

    def draw_menu(self):

        self.display.fill(DARK_GRAY)

        title = self.font_large.render(
            "Huzifa Snake Game",
            True,
            GOLD
        )

        self.display.blit(
            title,
            (WINDOW_WIDTH // 2 - 220, 100)
        )

        play_rect = pygame.Rect(
            WINDOW_WIDTH // 2 - 100,
            300,
            200,
            60
        )

        pygame.draw.rect(self.display, BLUE, play_rect)
        pygame.draw.rect(self.display, CYAN, play_rect, 3)

        play_text = self.font_medium.render(
            "PLAY",
            True,
            WHITE
        )

        self.display.blit(
            play_text,
            (play_rect.x + 55, play_rect.y + 15)
        )

        self.play_button = play_rect

    def draw_game(self):

        self.display.fill(BLACK)

        game_bg = pygame.Rect(
            150,
            50,
            GAME_AREA_WIDTH,
            GAME_AREA_HEIGHT
        )

        pygame.draw.rect(self.display, DARK_GRAY, game_bg)
        pygame.draw.rect(self.display, CYAN, game_bg, 3)

        # Grid
        for x in range(0, GAME_AREA_WIDTH, GRID_SIZE):
            pygame.draw.line(
                self.display,
                (40, 40, 40),
                (150 + x, 50),
                (150 + x, 50 + GAME_AREA_HEIGHT)
            )

        for y in range(0, GAME_AREA_HEIGHT, GRID_SIZE):
            pygame.draw.line(
                self.display,
                (40, 40, 40),
                (150, 50 + y),
                (150 + GAME_AREA_WIDTH, 50 + y)
            )

        self.snake.draw(self.display, 150, 50)
        self.food.draw(self.display, 150, 50)

        for particle in self.particles:
            particle.draw(self.display)

        # Info
        score_text = self.font_medium.render(
            f"Score: {self.score}",
            True,
            GOLD
        )

        level_text = self.font_small.render(
            f"Level: {self.level}",
            True,
            CYAN
        )

        length_text = self.font_small.render(
            f"Length: {len(self.snake.body)}",
            True,
            GREEN
        )

        self.display.blit(score_text, (800, 100))
        self.display.blit(level_text, (800, 160))
        self.display.blit(length_text, (800, 220))

    def draw_pause(self):

        overlay = pygame.Surface(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        overlay.set_alpha(180)
        overlay.fill(BLACK)

        self.display.blit(overlay, (0, 0))

        pause_text = self.font_large.render(
            "PAUSED",
            True,
            GOLD
        )

        self.display.blit(
            pause_text,
            (WINDOW_WIDTH // 2 - 120,
             WINDOW_HEIGHT // 2 - 50)
        )

    def draw_game_over(self):

        self.display.fill(DARK_GRAY)

        game_over = self.font_large.render(
            "GAME OVER",
            True,
            RED
        )

        score_text = self.font_medium.render(
            f"Score: {self.score}",
            True,
            GOLD
        )

        self.display.blit(
            game_over,
            (WINDOW_WIDTH // 2 - 180, 120)
        )

        self.display.blit(
            score_text,
            (WINDOW_WIDTH // 2 - 80, 220)
        )

        restart_rect = pygame.Rect(
            WINDOW_WIDTH // 2 - 100,
            350,
            200,
            60
        )

        pygame.draw.rect(self.display, BLUE, restart_rect)
        pygame.draw.rect(self.display, CYAN, restart_rect, 3)

        restart_text = self.font_medium.render(
            "RESTART",
            True,
            WHITE
        )

        self.display.blit(
            restart_text,
            (restart_rect.x + 28, restart_rect.y + 15)
        )

        self.restart_button = restart_rect

    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:

                if self.state == GameState.GAME:

                    if event.key == pygame.K_UP:
                        self.snake.set_direction((0, -GRID_SIZE))

                    elif event.key == pygame.K_DOWN:
                        self.snake.set_direction((0, GRID_SIZE))

                    elif event.key == pygame.K_LEFT:
                        self.snake.set_direction((-GRID_SIZE, 0))

                    elif event.key == pygame.K_RIGHT:
                        self.snake.set_direction((GRID_SIZE, 0))

                    elif event.key == pygame.K_SPACE:
                        self.state = GameState.PAUSE

                elif self.state == GameState.PAUSE:

                    if event.key == pygame.K_SPACE:
                        self.state = GameState.GAME

            if event.type == pygame.MOUSEBUTTONDOWN:

                mouse_pos = event.pos

                if self.state == GameState.MENU:

                    if self.play_button.collidepoint(mouse_pos):
                        self.start_game()

                elif self.state == GameState.GAME_OVER:

                    if self.restart_button.collidepoint(mouse_pos):
                        self.start_game()

        return True

    def run(self):

        running = True

        while running:

            dt = self.clock.tick(FPS) / 1000.0

            running = self.handle_events()

            self.update_game(dt)

            if self.state == GameState.MENU:
                self.draw_menu()

            elif self.state == GameState.GAME:
                self.draw_game()

            elif self.state == GameState.PAUSE:
                self.draw_game()
                self.draw_pause()

            elif self.state == GameState.GAME_OVER:
                self.draw_game_over()

            pygame.display.flip()

        pygame.quit()


if __name__ == "__main__":

    game = Game()
    game.run()