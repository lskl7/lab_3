"""Игровое поле «Игры в 15»."""

from typing import Iterator, Optional, Sequence

from fifteen_puzzle.model.exceptions import (
    EmptyCellClickError,
    InvalidDirectionError,
    InvalidMoveError,
    InvalidPositionError,
    InvalidTileSetError,
)
from fifteen_puzzle.model.tile import (
    BOARD_SIZE,
    TILE_COUNT,
    Direction,
    Position,
    Tile,
)


class Board:
    """Квадратное поле ``4×4`` с пятнадцатью фишками и одной пустой клеткой.

    Отвечает за хранение расстановки, контроль инвариантов поля и выполнение
    элементарных сдвигов. Проверка разрешимости и условий победы вынесены
    в модуль ``rules``.
    """

    size = BOARD_SIZE

    def __init__(
        self,
        cells: list[list[Optional[Tile]]],
        empty_position: Position,
    ) -> None:
        self._cells = cells
        self._empty_position = empty_position

    @classmethod
    def solved(cls) -> "Board":
        """Создать собранное поле: фишки 1..15 по порядку, пустая в углу."""
        cells: list[list[Optional[Tile]]] = []
        number = 1
        for row in range(cls.size):
            line: list[Optional[Tile]] = []
            for col in range(cls.size):
                if row == cls.size - 1 and col == cls.size - 1:
                    line.append(None)
                else:
                    line.append(Tile(number))
                    number += 1
            cells.append(line)
        return cls(cells, Position(cls.size - 1, cls.size - 1))

    @classmethod
    def from_values(
        cls,
        grid: Sequence[Sequence[Optional[int]]],
    ) -> "Board":
        """Построить поле из матрицы чисел (``None`` или ``0`` — пусто).

        :raises InvalidTileSetError: неверные размеры или дубликаты/пропуски.
        """
        if len(grid) != cls.size or any(len(row) != cls.size for row in grid):
            raise InvalidTileSetError(
                f"Поле должно иметь размер {cls.size}×{cls.size}."
            )

        seen: set[int] = set()
        cells: list[list[Optional[Tile]]] = []
        empty_pos: Optional[Position] = None

        for row_idx, row in enumerate(grid):
            line: list[Optional[Tile]] = []
            for col_idx, value in enumerate(row):
                if value is None or value == 0:
                    if empty_pos is not None:
                        raise InvalidTileSetError(
                            "На поле должна быть ровно одна пустая клетка."
                        )
                    empty_pos = Position(row_idx, col_idx)
                    line.append(None)
                else:
                    tile = Tile(value)
                    if tile.number in seen:
                        raise InvalidTileSetError(
                            f"Фишка №{tile.number} встречается "
                            "более одного раза."
                        )
                    seen.add(tile.number)
                    line.append(tile)
            cells.append(line)

        if empty_pos is None or len(seen) != TILE_COUNT:
            raise InvalidTileSetError(
                f"Поле должно содержать все фишки от 1 до {TILE_COUNT} "
                "и одну пустую клетку."
            )

        return cls(cells, empty_pos)

    @property
    def empty_position(self) -> Position:
        """Текущие координаты пустой клетки."""
        return self._empty_position

    def get(self, position: Position) -> Optional[Tile]:
        """Вернуть фишку в клетке или ``None``, если клетка пуста."""
        self._validate(position)
        return self._cells[position.row][position.col]

    def is_empty(self, position: Position) -> bool:
        """Проверить, является ли клетка пустой."""
        self._validate(position)
        return position == self._empty_position

    def is_tile_in_place(self, position: Position) -> bool:
        """Проверить, находится ли фишка на своей целевой позиции."""
        tile = self.get(position)
        return tile is not None and tile.target_position(self.size) == position

    def can_slide(self, position: Position) -> bool:
        """Можно ли сдвинуть фишку в указанной клетке в пустую."""
        if not self._in_bounds(position):
            return False
        return position.is_adjacent(self._empty_position)

    def movable_positions(self) -> tuple[Position, ...]:
        """Координаты всех фишек, которые можно сдвинуть на текущем шаге."""
        result: list[Position] = []
        for direction in Direction:
            candidate = self._empty_position.shifted(direction)
            if self._in_bounds(candidate):
                result.append(candidate)
        return tuple(result)

    def slide(self, position: Position) -> tuple[Tile, Position]:
        """Сдвинуть фишку из ``position`` в пустую клетку.

        :returns: пара ``(перемещённая фишка, её новая позиция)``.
        :raises InvalidPositionError: координаты вне поля.
        :raises EmptyCellClickError: выбрана пустая клетка.
        :raises InvalidMoveError: фишка не соседствует с пустой клеткой.
        """
        self._validate(position)
        if position == self._empty_position:
            raise EmptyCellClickError()
        if not position.is_adjacent(self._empty_position):
            raise InvalidMoveError(position.row, position.col)

        tile = self._cells[position.row][position.col]
        assert tile is not None  # гарантируется инвариантом пустой клетки
        target = self._empty_position

        self._cells[target.row][target.col] = tile
        self._cells[position.row][position.col] = None
        self._empty_position = position
        return tile, target

    def slide_direction(
        self,
        direction: Direction,
    ) -> tuple[Tile, Position, Position]:
        """Сдвинуть в пустую клетку фишку, движущуюся в заданном направлении.

        Например, при нажатии стрелки «Вверх» в пустую клетку поднимается
        фишка, расположенная под ней.

        :returns: тройка ``(фишка, исходная позиция, новая позиция)``.
        :raises InvalidDirectionError: в нужном направлении нет фишки.
        """
        source = self._empty_position.shifted(direction.opposite)
        if not self._in_bounds(source):
            raise InvalidDirectionError(direction.title)
        tile, target = self.slide(source)
        return tile, source, target

    def positions(self) -> Iterator[Position]:
        """Перебрать все клетки поля построчно."""
        for row in range(self.size):
            for col in range(self.size):
                yield Position(row, col)

    def values(self) -> tuple[tuple[Optional[int], ...], ...]:
        """Вернуть неизменяемую матрицу числовых значений клеток."""
        return tuple(
            tuple(tile.number if tile is not None else None for tile in row)
            for row in self._cells
        )

    def copy(self) -> "Board":
        """Создать независимую копию поля."""
        copied_cells = [list(row) for row in self._cells]
        return Board(copied_cells, self._empty_position)

    def _in_bounds(self, position: Position) -> bool:
        return (
            0 <= position.row < self.size
            and 0 <= position.col < self.size
        )

    def _validate(self, position: Position) -> None:
        """Убедиться, что координаты лежат в пределах поля."""
        if not self._in_bounds(position):
            raise InvalidPositionError(position.row, position.col)
