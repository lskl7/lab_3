"""Игровая сессия и статистика решённых головоломок."""

from dataclasses import dataclass
from typing import Optional

from fifteen_puzzle.model.game import Game, Move
from fifteen_puzzle.model.tile import Direction, Position


@dataclass
class Statistics:
    """Статистика игровой сессии."""

    games_solved: int = 0
    best_moves: Optional[int] = None
    total_moves: int = 0

    def record_victory(self, moves: int) -> None:
        """Зафиксировать успешно решённую головоломку."""
        self.games_solved += 1
        self.total_moves += moves
        if self.best_moves is None or moves < self.best_moves:
            self.best_moves = moves


class GameSession:
    """Серия партий с автоматическим подсчётом рекордов."""

    def __init__(self) -> None:
        self.stats = Statistics()
        self.game = Game()
        self._victory_recorded = self.game.is_solved

    def make_move(self, position: Position) -> Move:
        """Сделать ход мышью и обновить статистику при победе."""
        move = self.game.make_move(position)
        self._check_victory()
        return move

    def make_direction_move(self, direction: Direction) -> Move:
        """Сделать ход с клавиатуры и обновить статистику при победе."""
        move = self.game.make_direction_move(direction)
        self._check_victory()
        return move

    def undo(self) -> Move:
        """Отменить последний ход в текущей партии."""
        return self.game.undo()

    def restart_puzzle(self) -> None:
        """Начать текущую расстановку с первого хода."""
        self.game.restart()
        self._victory_recorded = self.game.is_solved

    def new_game(self) -> None:
        """Сгенерировать новую случайную расстановку."""
        self.game = Game()
        self._victory_recorded = self.game.is_solved

    def reset_statistics(self) -> None:
        """Сбросить статистику рекордов и начать новую партию."""
        self.stats = Statistics()
        self.new_game()

    def _check_victory(self) -> None:
        """Однократно записать результат при завершении партии."""
        if self.game.is_solved and not self._victory_recorded:
            self.stats.record_victory(self.game.moves_count)
            self._victory_recorded = True
