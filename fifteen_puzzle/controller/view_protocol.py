"""Абстракция представления, от которой зависит контроллер (принцип DIP)."""

from typing import Protocol

from fifteen_puzzle.controller.view_state import ViewState
from fifteen_puzzle.model import WindowSize


class GameView(Protocol):
    """Операции, которые контроллер может запросить у представления."""

    def render(self, state: ViewState) -> None:
        """Отобразить актуальное состояние головоломки."""

    def show_message(self, title: str, text: str) -> None:
        """Показать информационное сообщение."""

    def show_error(self, text: str) -> None:
        """Показать предупреждение об ошибке без завершения программы."""

    def apply_window_size(self, size: WindowSize) -> None:
        """Применить новый размер главного окна."""

    def close(self) -> None:
        """Корректно закрыть приложение."""
