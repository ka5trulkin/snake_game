import pygame

from game_object import Apple, BadFood, FieldThing, GameObject, Rock, Snake
from utils import Config, GameSounds, Move

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT
GRID_SIZE = Config.GRID_SIZE
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = Move.UP
DOWN = Move.DOWN
LEFT = Move.LEFT
RIGHT = Move.LEFT

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = Config.BACKGROUND_COLOR

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = Config.APPLE_COLOR

# Цвет змейки
SNAKE_COLOR = Config.SNAKE_COLOR

# Скорость движения змейки:
SPEED = Config.SPEED

# Настройка игрового окна:
screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Snake Game by Ka5trulkin')

# Настройка времени:
clock = pygame.time.Clock()


def handle_keys(snake: Snake) -> None:
    """Handles keyboard input for controlling the snake's direction."""
    snake.update_direction(pygame.key.get_pressed())


def check_quit_game() -> None:
    """Checks for the quit event and exits the game if it occurs."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()


def draw(
        snake: Snake,
        rock: Rock,
        apple: Apple,
        bad_food: BadFood) -> None:
    """Draws all game objects on the screen."""
    FieldThing.update_index(pygame.time.get_ticks())
    images = snake.draw()
    images.extend(rock.draw())
    images.append(apple.draw())
    images.append(bad_food.draw())
    if snake.is_crash:
        images.append(snake.draw_crash())
    screen.blits(images)


def draw_secondary(
        index: int,
        animation: dict[int, pygame.Surface],
        count: int) -> None:
    """Draws secondary animations like preview and game over screens."""
    if index < count:
        screen.blit(animation[index], (0, 0))
    else:
        screen.blit(animation[count - 1], (0, 0))


running = True


def main():
    """Main function to run the Snake game."""
    # Инициализация PyGame:
    pygame.init()
    game_object = GameObject()
    images = game_object.images
    icon = images.icon
    pygame.display.set_icon(icon)
    sounds = GameSounds()

    # Тут нужно создать экземпляры классов.
    snake = Snake(screen)
    snake.sounds = sounds
    rock = Rock(screen)
    apple = Apple(screen, snake.get_grids(), rock.positions)
    bad_food = BadFood(
        screen, snake.get_grids(), apple.position, rock.positions)

    # Preview initialization.
    preview_sound = sounds.preview
    index = 0
    preview = True
    preview_sound.play()

    # Rendering animation.
    while preview:
        clock.tick(6)
        draw_secondary(index, images.preview, Config.PREVIEW_ANIM_COUNT)
        index += 1
        preview = pygame.time.get_ticks() < 6000
        check_quit_game()
        pygame.display.flip()

    # Running initialization.
    background = images.background
    game_over_sound = sounds.game_over
    pygame.mixer_music.load(sounds.running_path)
    pygame.mixer_music.play(-1)

    while running:
        clock.tick(SPEED)

        # Play game.
        if not snake.is_game_over:
            screen.blit(background, (0, 0))
            handle_keys(snake)
            snake.check_collisions(apple, bad_food, rock)
            if not snake.is_crash:
                snake.move()
            draw(snake, rock, apple, bad_food)
        else:
            # Game over.
            pygame.mixer_music.stop()
            clock.tick(6)
            game_over_sound.play()
            start_time = pygame.time.get_ticks()
            index = 0
            label = pygame.font.Font('assets/fonts/pixel.ttf', 24)
            player_text = label.render('PLAYER SCORE', True, 'Blue')
            scores_text = label.render(f'{snake.scores}', True, 'White')
            player_rect = player_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
            scores_rect = scores_text.get_rect(center=(SCREEN_WIDTH // 2, 120))

            # Rendering animation.
            while pygame.time.get_ticks() - start_time < 5000:
                clock.tick(6)
                draw_secondary(
                    index, images.game_over, Config.GAME_OVER_ANIM_COUNT)
                index += 1
                screen.blits([
                    (player_text, player_rect),
                    (scores_text, scores_rect)
                ])
                check_quit_game()
                pygame.display.flip()

            # Restart game.
            snake.reset()
            rock.randomize_position()
            apple.randomize_position(
                snake=snake.get_grids(), rock=rock.positions)
            bad_food.randomize_position(
                snake=snake.get_grids(),
                apple=apple.position,
                rock=rock.positions)
            pygame.mixer_music.play()

        check_quit_game()
        pygame.display.flip()


if __name__ == '__main__':
    main()
