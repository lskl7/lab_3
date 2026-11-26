"""Неизменяемый снимок состояния интерфейса для отображения пользователю.

Представление получает только этот снимок и не обращается к классам модели
напрямую, что обеспечивает слабую связанность компонентов MVC.
"""

from dataclasses import dataclass

from fifteen_puzzle.model import Position

#: Матрица подписей клеток: числа ``"1"``..``"15"`` или ``""`` для пустой.
Cells = tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class ViewState:
    """Полное состояние экрана головоломки «Игра в 15»."""

    cells: Cells
    in_place: frozenset[Position]
    movable: frozenset[Position]
    locked: bool
    can_undo: bool
    status: str
    stats: str
