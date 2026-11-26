"""Одна партия головоломки «Игра в 15»."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional

from fifteen_puzzle.model.board import Board
from fifteen_puzzle.model.exceptions import (
    GameAlreadySolvedError,
    NoMovesToUndoError,
    UnsolvableBoardError,
)
from fifteen_puzzle.model.rules import is_solvable, is_solved, shuffle_board
from fifteen_puzzle.model.tile import Direction, Position, Tile


class GameStatus(Enum):
    """Текущее состояние партии."""

    IN_PROGRESS = auto()
    SOLVED = auto()


@dataclass(frozen=True)
class Move:
    """Запись об одном выполненном перемещении фишки."""

    tile: Tile
    from_pos: Position
    to_pos: Position


class Game:
    """Партия головоломки: управление ходами, историей и проверкой победы."""

    def __init__(self, board: Optional[Board] = None) -> None:
        initial = board.copy() if board is not None else shuffle_board()
        if not is_solvable(initial):
            raise UnsolvableBoardError()
        self._initial_board = initial.copy()
        self.board = initial
        self._history: list[Move] = []
        self.status = (
            GameStatus.SOLVED if is_solved(self.board)
            else GameStatus.IN_PROGRESS
        )

    @property
    def is_solved(self) -> bool:
        """Собрана ли головоломка."""
        return self.status is GameStatus.SOLVED

    @property
    def moves_count(self) -> int:
        """Количество ходов, сделанных в текущей партии."""
        return len(self._history)

    @property
    def can_undo(self) -> bool:
        """Доступна ли отмена последнего хода."""
        return bool(self._history) and not self.is_solved

    @property
    def history(self) -> tuple[Move, ...]:
        """Неизменяемая история совершённых ходов."""
        return tuple(self._history)

    def make_move(self, position: Position) -> Move:
        """Сдвинуть фишку в клетке ``position`` в пустую клетку.

        :raises GameAlreadySolvedError: головоломка уже собрана.
        :raises InvalidPositionError: координаты вне поля.
        :raises EmptyCellClickError: нажата пустая клетка.
        :raises InvalidMoveError: фишка не соседствует с пустой клеткой.
        """
        if self.is_solved:
            raise GameAlreadySolvedError()
        tile, target = self.board.slide(position)
        move = Move(tile=tile, from_pos=position, to_pos=target)
        self._history.append(move)
        self._update_status()
        return move

    def make_direction_move(self, direction: Direction) -> Move:
        """Сдвинуть фишку в указанном направлении с клавиатуры.

        :raises GameAlreadySolvedError: головоломка уже собрана.
        :raises InvalidDirectionError: сдвиг в эту сторону невозможен.
        """
        if self.is_solved:
            raise GameAlreadySolvedError()
        tile, source, target = self.board.slide_direction(direction)
        move = Move(tile=tile, from_pos=source, to_pos=target)
        self._history.append(move)
        self._update_status()
        return move

    def undo(self) -> Move:
        """Отменить последний выполненный ход.

        :raises GameAlreadySolvedError: завершённую партию нельзя откатить.
        :raises NoMovesToUndoError: история ходов пуста.
        """
        if self.is_solved:
            raise GameAlreadySolvedError()
        if not self._history:
            raise NoMovesToUndoError()
        last_move = self._history.pop()
        self.board.slide(last_move.to_pos)
        return last_move

    def restart(self) -> None:
        """Вернуть поле в исходную расстановку текущей партии."""
        self.board = self._initial_board.copy()
        self._history.clear()
        self.status = (
            GameStatus.SOLVED if is_solved(self.board)
            else GameStatus.IN_PROGRESS
        )

    def correct_positions(self) -> frozenset[Position]:
        """Множество позиций, на которых фишки уже стоят на своих местах."""
        return frozenset(
            pos for pos in self.board.positions()
            if self.board.is_tile_in_place(pos)
        )

    def _update_status(self) -> None:
        """Пересчитать статус партии после хода."""
        if is_solved(self.board):
            self.status = GameStatus.SOLVED
