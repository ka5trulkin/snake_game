from random import choice
from typing import Optional

from pygame import K_DOWN, K_LEFT, K_RIGHT, K_UP, Surface
from pygame.key import ScancodeWrapper

from utils import Config, Field, GameImages, GameSounds, Move


class SnakeSlice:
    """Represents a single segment of the snake's body or head."""

    def __init__(
            self, position: tuple[int, int],
            image: Surface,
            move: Move) -> None:
        self.position = position
        self.image = image
        self.move = move


class GameObject:
    """Base class for all game objects."""

    field = Field()

    def __init__(
            self, surface: Optional[Surface] = None) -> None:
        self.surface = surface
        self.position = self.field.get_center()
        self.images = GameImages()
        self.body_color: tuple[int, int, int] = Config.BACKGROUND_COLOR

    def draw(self):
        """Draws the game object on the surface."""
        pass


class FieldThing(GameObject):
    """Base class for game objects that occupy a grid position
    and can be randomized.
    """

    _time = 0
    _tick_count = 0
    index = 0

    def __init__(
            self, surface: Optional[Surface] = None) -> None:
        super().__init__(surface)
        self.things: dict[int, Surface]
        self.thing: Surface

    @classmethod
    def update_index(cls, current_time: int) -> None:
        """Updates the animation index based on the current time."""
        if current_time - cls._time >= Config.ANIM_TIME:
            cls._tick_count += 1
            cls._time = current_time
        cls.index = cls._tick_count % Config.FRUIT_ANIM_COUNT

    def randomize_position(self, **kwargs) -> None:
        """Randomizes the position of the game object on the grid."""
        pass


class Apple(FieldThing):
    """Represents an apple in the game, a food item for the snake."""

    def __init__(
            self,
            surface: Optional[Surface] = None,
            snake_position: tuple[tuple[int, int], ...] = (),
            rocks_position: tuple[tuple[int, int], ...] = ()) -> None:
        super().__init__(surface)
        self.rocks = rocks_position
        self.randomize_position(snake=snake_position)
        self.things = self.images.get_food()
        self.thing = self.things[self.index]
        self.body_color = Config.APPLE_COLOR

    def draw(self) -> tuple[Surface, tuple[int, int]]:
        """Draws the apple on the surface."""
        self.thing = self.things[self.index]
        return self.thing, self.field.get_coordinates(self.position)

    def randomize_position(self, **kwargs) -> None:
        """Randomizes the apple's position, avoiding snake,
        rocks, and bad food.
        """
        while True:
            filled_grids = list(kwargs['snake'])
            if 'rock' in kwargs:
                self.rocks = kwargs['rock']
            filled_grids.extend(self.rocks)
            bad_food = kwargs.get('bad_food', None)
            if bad_food:
                filled_grids.append(bad_food)
            new_position = choice(choice(self.field.grid_field))
            if new_position not in filled_grids:
                self.position = new_position
                break


class BadFood(FieldThing):
    """Represents a bad food item that shrinks the snake."""

    def __init__(
            self,
            surface: Surface,
            snake_position: tuple[tuple[int, int], ...],
            apple_position: tuple[int, int],
            rocks_position: tuple[tuple[int, int], ...]) -> None:
        super().__init__(surface)
        self.rocks = rocks_position
        self.randomize_position(snake=snake_position, apple=apple_position)
        self.things = self.images.bad_food
        self.thing = self.things[self.index]

    def draw(self) -> tuple[Surface, tuple[int, int]]:
        """Draws the bad food on the surface."""
        self.thing = self.things[self.index]
        return self.thing, self.field.get_coordinates(self.position)

    def randomize_position(self, **kwargs) -> None:
        """Randomizes the bad food's position, avoiding snake,
        apple, and rocks.
        """
        while True:
            filled_grids = list(kwargs['snake'])
            if 'rock' in kwargs:
                self.rocks = kwargs['rock']
            filled_grids.extend(self.rocks)
            filled_grids.append(kwargs['apple'])
            new_position = choice(choice(self.field.grid_field))
            if new_position not in filled_grids:
                self.position = new_position
                break


class Rock(FieldThing):
    """Represents a rock obstacle in the game."""

    def __init__(self, surface: Surface) -> None:
        super().__init__(surface)
        self.positions: tuple[tuple[int, int], ...]
        self.randomize_position()
        self.things = self.images.rock
        self.thing = self.things[self.index]

    def draw(self) -> tuple[tuple[Surface, tuple[int, int]], ...]:
        """Draws the rock obstacles on the surface."""
        self.thing = self.things[self.index]
        return tuple([
            (self.thing, self.field.get_coordinates(position))
            for position in self.positions])

    def randomize_position(self, **kwargs) -> None:
        """Randomizes the positions of the rock obstacles."""
        left_side = self.field.grid_field[:self.field.grid_width // 2]
        right_side = self.field.grid_field[self.field.grid_width // 2:]
        self.positions = choice(choice(left_side)), choice(choice(right_side))


class Crash(FieldThing):
    """Manages the crash animation of the snake."""

    def __init__(self, surface: Optional[Surface] = None) -> None:
        super().__init__(surface)
        self.things = self.images.crash
        self.thing = self.things[self.index]
        self.crash_index = 0
        self.prev_index = -1

    def draw(self) -> tuple[Surface, tuple[int, int]]:
        """Draws the current frame of the crash animation."""
        self.thing = self.things[self.crash_index]
        x, y = self.field.get_coordinates(self.position)
        half_grid = Config.GRID_SIZE // 2
        head_center = x - half_grid, y - half_grid
        return self.thing, head_center

    def crash(
            self,
            head_position: tuple[int, int]
    ) -> tuple[bool, tuple[Surface, tuple[int, int]]]:
        """Manages the crash animation sequence."""
        is_crash = True
        if self.prev_index == -1:
            self.position = head_position
            self.crash_index = 0
            self.prev_index = self.index
        else:
            if self.prev_index != self.index:
                self.crash_index += 1
                self.prev_index = self.index
                if self.crash_index == Config.CRASH_ANIM_COUNT - 1:
                    self.prev_index = -1
                    is_crash = False
        return is_crash, self.draw()


class Snake(GameObject):
    """Represents the snake player in the game."""

    def __init__(
            self,
            surface: Optional[Surface] = None,
            sounds: Optional[GameSounds] = None) -> None:
        super().__init__(surface)
        self.head = SnakeSlice(
            self.position, self.images.get_head(Move.RIGHT), Move.RIGHT)
        self.positions: list[SnakeSlice] = []
        self.tail: Optional[SnakeSlice] = None
        self.is_crash: bool = False
        self.is_game_over: bool = False
        self.crash = Crash(self.surface)
        self.direction = Move.RIGHT
        self.body_color = Config.SNAKE_COLOR
        self.sounds = sounds
        self.scores = 0

    def reset(self) -> None:
        """Resets the snake to its initial state."""
        self.head.position = self.field.get_center()
        self.head.image = self.images.get_head(Move.RIGHT)
        self.head.move = Move.RIGHT
        self.positions.clear()
        self.tail = None
        self.is_crash = False
        self.is_game_over = False
        self.crash.prev_index = -1
        self.scores = 0

    def draw(self) -> list[tuple[Surface, tuple[int, int]]]:
        """Draws the snake's head, body, and tail on the surface."""
        # Head.
        images = [
            (self.head.image, self.field.get_coordinates(self.head.position))
        ]
        # Body.
        images.extend([
            (position.image, self.field.get_coordinates(position.position))
            for position in self.positions])
        # Tail.
        if self.tail:
            images.append((
                self.tail.image,
                self.field.get_coordinates(self.tail.position)))
        return images

    def update_direction(self, keys: ScancodeWrapper) -> None:
        """Updates the snake's direction based on keyboard input."""
        if keys[K_LEFT] and self.head.move not in (Move.LEFT, Move.RIGHT):
            self.get_head_position(Move.LEFT)
        elif keys[K_RIGHT] and self.head.move not in (Move.RIGHT, Move.LEFT):
            self.get_head_position(Move.RIGHT)
        elif keys[K_UP] and self.head.move not in (Move.UP, Move.DOWN):
            self.get_head_position(Move.UP)
        elif keys[K_DOWN] and self.head.move not in (Move.DOWN, Move.UP):
            self.get_head_position(Move.DOWN)

    def get_head_position(self, move: Move) -> None:
        """Sets the snake's head image and movement direction."""
        self.head.image = self.images.get_head(move)
        self.head.move = move

    def move(self) -> None:
        """Moves the snake one step forward in its current direction."""
        head = self.head
        new_tail = None
        # Body.
        if self.positions:
            body = self.positions[0]
            if body.move == head.move:
                self.positions.insert(
                    0,
                    SnakeSlice(
                        head.position,
                        self.images.get_body(body.move), body.move))
            else:
                self.positions.insert(
                    0,
                    SnakeSlice(
                        head.position,
                        self.images.get_corner(body.move, head.move),
                        head.move))
            new_tail = self.positions.pop(-1)
        # Tail
        if self.tail:
            tail = self.tail
            tail.position = new_tail.position if new_tail else head.position
            tail.image = self.images.get_tail(
                new_tail.move if new_tail else head.move)
            tail.move = new_tail.move if new_tail else head.move
        # Head.
        head.position = self.field.get_direction(
            head.move, head.position)

    def get_grids(self) -> tuple[tuple[int, int], ...]:
        """Returns a tuple of all grid positions occupied by the snake."""
        grids = [self.head.position]
        grids.extend([position.position for position in self.positions])
        if self.tail:
            grids.append(self.tail.position)
        return tuple(grids)

    def _eat_apple(
            self,
            apple: Apple,
            bad_food_position: tuple[int, int]) -> None:
        if self.sounds:
            self.sounds.food.play()
        snake_slice = (SnakeSlice(self.head.position, self.images.get_tail(
            self.head.move), self.head.move))
        if self.tail is None:
            self.tail = snake_slice
        else:
            self.positions.append(snake_slice)
        apple.randomize_position(
            snake=self.get_grids(), bad_food=bad_food_position)
        apple.things = apple.images.get_food()
        self.scores += Config.SCORE

    def _eat_bad_food(
            self,
            bad_food: BadFood,
            apple_position: tuple[int, int]) -> None:
        if self.sounds:
            self.sounds.bad_food.play()
        if self.positions:
            self.positions.pop(-1)
        elif self.tail:
            self.tail = None
        bad_food.randomize_position(
            snake=self.get_grids(), apple=apple_position)
        if self.scores > 0:
            self.scores -= Config.SCORE

    def _update_head_on_crash(self, move: Move) -> None:
        self.get_head_position(move)
        self.head.position = self.field.get_direction(
            move, self.head.position)

    def _update_on_crash(self) -> None:
        if self.sounds:
            self.sounds.crash.play()
        self.is_crash = True
        if self.positions:
            self.positions.clear()
        if self.tail:
            self.tail = None
        match self.head.move:
            case Move.UP:
                self._update_head_on_crash(Move.DOWN)
            case Move.DOWN:
                self._update_head_on_crash(Move.UP)
            case Move.RIGHT:
                self._update_head_on_crash(Move.LEFT)
            case Move.LEFT:
                self._update_head_on_crash(Move.RIGHT)

    def draw_crash(self) -> tuple[Surface, tuple[int, int]]:
        """Draws the crash animation at the snake's head position."""
        is_wait, draw = self.crash.crash(self.head.position)
        self.is_crash = is_wait
        return draw

    def check_collisions(
            self,
            apple: Apple,
            bad_food: BadFood,
            rocks: Rock) -> None:
        """Checks for collisions with apples, bad food, rocks,
        and its own body.
        """
        head_rect = self.head.image.get_rect(
            topleft=self.field.get_coordinates(self.head.position))
        apple_rect = apple.thing.get_rect(
            topleft=apple.field.get_coordinates(apple.position))
        bad_rect = bad_food.thing.get_rect(
            topleft=bad_food.field.get_coordinates(bad_food.position))
        rocks_rect = [
            rocks.thing.get_rect(topleft=self.field.get_coordinates(grids))
            for grids in rocks.positions]
        body_rect = [
            self.head.image.get_rect(topleft=self.field.get_coordinates(grids))
            for grids in self.get_grids()]
        body_rect.pop(0)  # Remove head.

        if head_rect.colliderect(apple_rect):
            self._eat_apple(apple, bad_food.position)
        elif head_rect.colliderect(bad_rect):
            self._eat_bad_food(bad_food, apple.position)
        elif head_rect.collidelist(rocks_rect) != -1:
            self._update_on_crash()
            self.scores = 0
        elif head_rect.collidelist(body_rect) != -1:
            self._update_on_crash()
            self.is_game_over = True
