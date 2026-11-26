"""Абстракция обработчиков действий пользователя, нужная представлению."""

from typing import Protocol

from fifteen_puzzle.model import Direction, WindowSize


class UserActions(Protocol):
    """Действия, которые представление передаёт контроллеру."""

    @property
    def window_size(self) -> WindowSize:
        """Текущий размер главного окна."""

    def handle_cell_click(self, row: int, col: int) -> None:
        """Пользователь щёлкнул по клетке поля."""

    def handle_direction(self, direction: Direction) -> None:
        """Пользователь нажал клавишу направления."""

    def handle_undo(self) -> None:
        """Пользователь запросил отмену последнего хода."""

    def handle_restart(self) -> None:
        """Пользователь перезапустил текущую расстановку."""

    def handle_new_game(self) -> None:
        """Пользователь начал новую партию."""

    def handle_reset_stats(self) -> None:
        """Пользователь сбросил статистику."""

    def handle_window_size(self, size: WindowSize) -> None:
        """Пользователь выбрал готовый размер окна."""

    def handle_custom_window_size(self, width: str, height: str) -> bool:
        """Пользователь ввёл произвольный размер окна вручную."""

    def handle_exit(self) -> None:
        """Пользователь закрывает приложение."""
