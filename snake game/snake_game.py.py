import pygame
import sys
import random

# --- Configuration ---
CELL_SIZE = 15
GRID_WIDTH = 40
GRID_HEIGHT = 30
FPS = 10  # Snake speed

# --- Colors ---
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
WHITE = (255, 255, 255)
RED = (255, 60, 60)
YELLOW = (255, 215, 0)

# --- Directions ---
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Image size matches cell size
IMAGE_SIZE = (CELL_SIZE, CELL_SIZE)

# --- Utility Functions ---

def random_empty_position(snake):
    """Finds a random grid position not currently occupied by the snake."""
    while True:
        p = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if p not in snake:
            return p

def draw_gradient_background(surface):
    """Draws a simple vertical gradient background."""
    for y in range(GRID_HEIGHT * CELL_SIZE):
        color = (0, int(50 + y * 0.2), int(100 + y * 0.3))
        pygame.draw.line(surface, color, (0, y), (GRID_WIDTH * CELL_SIZE, y))

def load_and_scale_image(file_name, size):
    """Loads an image, scales it, and exits with error if missing."""
    try:
        img = pygame.image.load(file_name).convert_alpha()
        return pygame.transform.scale(img, size)
    except pygame.error as e:
        print("-" * 60)
        print(f"FATAL ERROR: Image file missing or corrupt: '{file_name}'")
        print("Details:", e)
        print("ACTION REQUIRED: Ensure all images are in the same folder as the script.")
        print("-" * 60)
        pygame.quit()
        sys.exit()

# --- Main Game Logic ---

def main():
    pygame.init()
    screen = pygame.display.set_mode((GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()
    
    # Initialize font
    try:
        font = pygame.font.SysFont("consolas", 28, bold=True)
    except:
        font = pygame.font.Font(None, 36)

    # --- IMAGE LOADING ---
    snake_head_img = load_and_scale_image("snake head.png", IMAGE_SIZE)
    snake_body_img = load_and_scale_image("snake body.png", IMAGE_SIZE)
    
    fruit_imgs = [
        load_and_scale_image("fruits1.png", IMAGE_SIZE),
        load_and_scale_image("fruits2.png", IMAGE_SIZE),
        load_and_scale_image("fruits3.png", IMAGE_SIZE),
        load_and_scale_image("fruits4.png", IMAGE_SIZE),
    ]

    def draw_food(surface, pos, food_index):
        x, y = pos
        img = fruit_imgs[food_index % len(fruit_imgs)]
        surface.blit(img, (x * CELL_SIZE, y * CELL_SIZE))

    def reset_game():
        start = (GRID_WIDTH // 2, GRID_HEIGHT // 2)
        snake = [start, (start[0] - 1, start[1]), (start[0] - 2, start[1])]
        direction = RIGHT
        next_direction = RIGHT
        food = random_empty_position(snake)
        score = 0
        fruit_index = 0
        return snake, direction, next_direction, food, score, fruit_index

    snake, direction, next_direction, food, score, fruit_index = reset_game()
    game_over = False
    pause = False

    # --- MAIN GAME LOOP ---
    while True:
        # --- Input handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w) and direction != DOWN:
                    next_direction = UP
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != UP:
                    next_direction = DOWN
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != RIGHT:
                    next_direction = LEFT
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != LEFT:
                    next_direction = RIGHT
                elif event.key == pygame.K_SPACE and not game_over:
                    pause = not pause
                elif event.key in (pygame.K_r, pygame.K_RETURN):
                    snake, direction, next_direction, food, score, fruit_index = reset_game()
                    game_over = False
                    pause = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        # --- Update ---
        if not game_over and not pause:
            direction = next_direction
            head_x, head_y = snake[0]
            dx, dy = direction
            new_head = (head_x + dx, head_y + dy)

            # Wrap around edges
            new_head = (
                new_head[0] % GRID_WIDTH,
                new_head[1] % GRID_HEIGHT
            )

            # Self-collision
            if new_head in snake:
                game_over = True
            else:
                snake.insert(0, new_head)
                if new_head == food:
                    score += 1
                    fruit_index += 1
                    food = random_empty_position(snake)
                else:
                    snake.pop()

        # --- Draw ---
        draw_gradient_background(screen)
        draw_food(screen, food, fruit_index)

        for i, segment in enumerate(snake):
            x, y = segment
            rect = (x * CELL_SIZE, y * CELL_SIZE)
            if i == 0:
                screen.blit(snake_head_img, rect)
            else:
                screen.blit(snake_body_img, rect)

        score_box = pygame.Surface((150, 40), pygame.SRCALPHA)
        score_box.fill((0, 0, 0, 120))
        screen.blit(score_box, (10, 10))
        score_text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (20, 15))

        if pause and not game_over:
            msg = font.render("Paused - Press SPACE", True, WHITE)
            rect = msg.get_rect(center=(GRID_WIDTH * CELL_SIZE // 2, GRID_HEIGHT * CELL_SIZE // 2))
            screen.blit(msg, rect)

        if game_over:
            overlay = pygame.Surface((GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            over1 = font.render("GAME OVER!", True, RED)
            over2 = font.render("Press R/Enter to Restart", True, WHITE)
            
            rect1 = over1.get_rect(center=(GRID_WIDTH * CELL_SIZE // 2, GRID_HEIGHT * CELL_SIZE // 2 - 30))
            rect2 = over2.get_rect(center=(GRID_WIDTH * CELL_SIZE // 2, GRID_HEIGHT * CELL_SIZE // 2 + 30))
            
            screen.blit(over1, rect1)
            screen.blit(over2, rect2)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()