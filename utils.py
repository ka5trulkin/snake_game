from enum import Enum
from random import randint

import pygame
from pygame import Surface


class Move(Enum):
    """Represents the possible movement directions for the snake."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class Config:
    """Stores game configuration settings."""

    SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
    GRID_SIZE = 20
    BACKGROUND_COLOR = (0, 0, 0)
    APPLE_COLOR = (255, 0, 0)
    SNAKE_COLOR = (0, 255, 0)
    SPEED = 12
    ANIM_TIME = 200
    FRUIT_ANIM_COUNT = 4
    CRASH_ANIM_COUNT = 6
    PREVIEW_ANIM_COUNT = 20
    GAME_OVER_ANIM_COUNT = 7
    FOOD_COUNT = 6
    SCORE = 100


class Field:
    """Manages the game grid and coordinates."""

    def __init__(self) -> None:
        self.grid_width = Config.SCREEN_WIDTH // Config.GRID_SIZE
        self.grid_height = Config.SCREEN_HEIGHT // Config.GRID_SIZE
        self.grid_field = self._init_grid_field()

    def _init_grid_field(self) -> tuple[tuple[tuple[int, int], ...], ...]:
        return tuple(
            tuple((x, y) for y in range(self.grid_height))
            for x in range(self.grid_width))

    def get_center(self) -> tuple[int, int]:
        """Returns the center coordinates of the grid."""
        x_center = self.grid_width // 2
        y_center = self.grid_height // 2
        return x_center, y_center

    def get_coordinates(self, grids: tuple[int, int]) -> tuple[int, int]:
        """Converts grid coordinates to pixel coordinates."""
        grid = self.grid_field[grids[0]][grids[1]]
        x, y = grid[0] * Config.GRID_SIZE, grid[1] * Config.GRID_SIZE
        return x, y

    def _get_next_grids(
            self, move: Move,
            grids: tuple[int, int]) -> tuple[int, int]:
        x = grids[0] + move.value[0]
        y = grids[1] + move.value[1]
        return x, y

    def get_direction(
            self, move: Move,
            grids: tuple[int, int]) -> tuple[int, int]:
        """Calculates the next grid coordinates based on the given move,
        handling wrap-around at the screen edges.
        """
        x_last_index = self.grid_width - 1
        y_last_index = self.grid_height - 1
        x = 0
        y = 1
        match move:
            case Move.UP:
                if grids[y] == 0:
                    return (grids[x], y_last_index)
                else:
                    return self._get_next_grids(Move.UP, grids)
            case Move.DOWN:
                if grids[y] == y_last_index:
                    return (grids[x], 0)
                else:
                    return self._get_next_grids(Move.DOWN, grids)
            case Move.LEFT:
                if grids[x] == 0:
                    return (x_last_index, grids[y])
                else:
                    return self._get_next_grids(Move.LEFT, grids)
            case Move.RIGHT:
                if grids[x] == x_last_index:
                    return (0, grids[y])
                else:
                    return self._get_next_grids(Move.RIGHT, grids)
            case _:
                raise ValueError(
                    f'next_move: {move} grids: {grids}')


class GameImages:
    """Loads and provides access to all game images."""

    def __init__(self) -> None:
        self.icon = pygame.image.load(
            'assets/images/game_logo.png').convert_alpha()

        self.background = pygame.image.load(
            'assets/images/background.png').convert()

        self.head = {
            Move.UP: pygame.image.load(
                'assets/images/head/head_up.png').convert_alpha(),
            Move.RIGHT: pygame.image.load(
                'assets/images/head/head_right.png').convert_alpha(),
            Move.DOWN: pygame.image.load(
                'assets/images/head/head_down.png').convert_alpha(),
            Move.LEFT: pygame.image.load(
                'assets/images/head/head_left.png').convert_alpha()}

        self.body = {
            'x': pygame.image.load(
                'assets/images/body/body_x.png').convert_alpha(),
            'y': pygame.image.load(
                'assets/images/body/body_y.png').convert_alpha()}

        self.corner = {
            'up_right': pygame.image.load(
                'assets/images/corner/corner_u_r.png').convert_alpha(),
            'right_down': pygame.image.load(
                'assets/images/corner/corner_r_d.png').convert_alpha(),
            'down_left': pygame.image.load(
                'assets/images/corner/corner_d_l.png').convert_alpha(),
            'left_up': pygame.image.load(
                'assets/images/corner/corner_l_u.png').convert_alpha()}

        self.tail = {
            Move.UP: pygame.image.load(
                'assets/images/tail/tail_up.png').convert_alpha(),
            Move.RIGHT: pygame.image.load(
                'assets/images/tail/tail_right.png').convert_alpha(),
            Move.DOWN: pygame.image.load(
                'assets/images/tail/tail_down.png').convert_alpha(),
            Move.LEFT: pygame.image.load(
                'assets/images/tail/tail_left.png').convert_alpha()}

        self.food = {
            i: {
                j: pygame.image.load(
                    f'assets/images/food/food_{i}_{j}.png').convert_alpha()
                for j in range(Config.FRUIT_ANIM_COUNT)
            } for i in range(Config.FOOD_COUNT)}

        self.bad_food = {
            i: pygame.image.load(
                f'assets/images/bad_food/bad_food_{i}.png').convert_alpha()
            for i in range(Config.FRUIT_ANIM_COUNT)}

        self.rock = {
            i: pygame.image.load(
                f'assets/images/rock/rock_{i}.png').convert_alpha()
            for i in range(Config.FRUIT_ANIM_COUNT)}

        self.crash = {
            i: pygame.image.load(
                f'assets/images/crash/crash_{i}.png').convert_alpha()
            for i in range(Config.CRASH_ANIM_COUNT)}

        self.preview = {
            i: pygame.image.load(
                f'assets/images/start_game/start_game_{i}.png').convert()
            for i in range(Config.PREVIEW_ANIM_COUNT)}

        self.game_over = {
            i: pygame.image.load(
                f'assets/images/game_over/game_over_{i}.png').convert()
            for i in range(Config.GAME_OVER_ANIM_COUNT)}

    def get_corner(self, from_move: Move, move: Move) -> Surface:
        """Returns the appropriate corner image based on the previous
        and current movement directions.
        """
        match (from_move, move):
            case (Move.DOWN, Move.RIGHT) | (Move.LEFT, Move.UP):
                return self.corner['up_right']
            case (Move.UP, Move.RIGHT) | (Move.LEFT, Move.DOWN):
                return self.corner['right_down']
            case (Move.RIGHT, Move.DOWN) | (Move.UP, Move.LEFT):
                return self.corner['down_left']
            case (Move.RIGHT, Move.UP) | (Move.DOWN, Move.LEFT):
                return self.corner['left_up']
            case _:
                raise ValueError(f'from_move: {from_move} move: {move}')

    def get_body(self, move: Move) -> Surface:
        """Returns the appropriate body segment image based on
        the movement direction.
        """
        if move in (Move.LEFT, Move.RIGHT):
            return self.body['x']
        else:
            return self.body['y']

    def get_head(self, move: Move) -> Surface:
        """Returns the appropriate head image based on the
        movement direction.
        """
        return self.head[move]

    def get_tail(self, move: Move) -> Surface:
        """Returns the appropriate tail image based on the
        movement direction.
        """
        return self.tail[move]

    def get_food(self) -> dict[int, Surface]:
        """Returns a random food image."""
        return self.food[randint(0, len(self.food) - 1)]


class GameSounds:
    """Loads and manages game sound effects and music."""

    def __init__(self) -> None:
        self.preview = pygame.mixer.Sound('assets/sounds/start_game.mp3')
        self.food = pygame.mixer.Sound('assets/sounds/food.wav')
        self.bad_food = pygame.mixer.Sound('assets/sounds/bad_food.wav')
        self.crash = pygame.mixer.Sound('assets/sounds/crash.wav')
        self.game_over = pygame.mixer.Sound('assets/sounds/game_over.mp3')
        self.running_path = 'assets/sounds/egypt.mp3'
