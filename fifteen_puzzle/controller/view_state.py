"""Неизменяемый снимок состояния интерфейса для отображения пользователю"""

from dataclasses import dataclass
from fifteen_puzzle.model import Position

Cells = tuple[tuple[str, ...], ...]

@dataclass(frozen=True)
class ViewState:
    """Состояние экрана головоломки"""

    cells: Cells
    in_place: frozenset[Position]
    movable: frozenset[Position]
    locked: bool
    can_undo: bool
    status: str
    stats: str
