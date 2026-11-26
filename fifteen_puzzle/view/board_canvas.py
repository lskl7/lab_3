"""Масштабируемый холст игрового поля «Игры в 15»."""

import tkinter as tk
from typing import Callable, Optional

from fifteen_puzzle.controller import ViewState
from fifteen_puzzle.model import BOARD_SIZE, Position
from fifteen_puzzle.view import theme
from fifteen_puzzle.view.geometry import BoardGeometry, Rect

CellHandler = Callable[[int, int], None]


class BoardCanvas(tk.Canvas):
    """Игровое поле 4×4, автоматически масштабируемое при ресайзе окна."""

    def __init__(self, master: tk.Misc, on_cell_click: CellHandler) -> None:
        super().__init__(
            master,
            background=theme.BACKGROUND,
            highlightthickness=0,
        )
        self._on_cell_click = on_cell_click
        self._state: Optional[ViewState] = None
        self.bind("<Configure>", lambda _event: self._redraw())
        self.bind("<Button-1>", self._handle_click)

    def show(self, state: ViewState) -> None:
        """Сохранить новый снимок состояния и перерисовать поле."""
        self._state = state
        self.configure(cursor="arrow" if state.locked else "hand2")
        self._redraw()

    def _geometry(self) -> BoardGeometry:
        return BoardGeometry(
            self.winfo_width(),
            self.winfo_height(),
            BOARD_SIZE,
        )

    def _handle_click(self, event: tk.Event) -> None:
        cell = self._geometry().cell_at(event.x, event.y)
        if cell is not None:
            self._on_cell_click(*cell)

    def _redraw(self) -> None:
        self.delete("all")
        if self._state is None:
            return
        geometry = self._geometry()
        if geometry.side <= 0:
            return

        # Подложка и внешняя рамка игрового поля.
        frame_pad = max(geometry.cell * 0.08, 4)
        bx1, by1, bx2, by2 = geometry.board_rect
        self.create_rectangle(
            bx1 - frame_pad,
            by1 - frame_pad,
            bx2 + frame_pad,
            by2 + frame_pad,
            fill=theme.BOARD_BG,
            outline=theme.BOARD_BORDER,
            width=theme.BOARD_BORDER_WIDTH,
        )

        for row, line in enumerate(self._state.cells):
            for col, label in enumerate(line):
                self._draw_cell(geometry, row, col, label)

    def _draw_cell(
        self,
        geometry: BoardGeometry,
        row: int,
        col: int,
        label: str,
    ) -> None:
        assert self._state is not None
        padding = max(geometry.cell * theme.TILE_PADDING_RATIO, 2)
        rect = _shrink(geometry.cell_rect(row, col), padding)

        if not label:
            self.create_rectangle(
                *rect,
                fill=theme.EMPTY_CELL,
                outline="",
            )
            return

        pos = Position(row, col)
        in_place = pos in self._state.in_place
        fill = theme.TILE_IN_PLACE_BG if in_place else theme.TILE_BG
        outline = (
            theme.TILE_IN_PLACE_BORDER if in_place else theme.TILE_BORDER
        )
        text_color = (
            theme.TILE_IN_PLACE_TEXT if in_place else theme.TILE_TEXT
        )

        self.create_rectangle(
            *rect,
            fill=fill,
            outline=outline,
            width=theme.TILE_BORDER_WIDTH,
        )

        font_size = max(int(geometry.cell * theme.TILE_FONT_RATIO), 10)
        cx = (rect[0] + rect[2]) / 2
        cy = (rect[1] + rect[3]) / 2
        self.create_text(
            cx,
            cy,
            text=label,
            fill=text_color,
            font=(theme.TILE_FONT_FAMILY, font_size, "bold"),
        )


def _shrink(rect: Rect, padding: float) -> Rect:
    """Уменьшить прямоугольник на ``padding`` пикселей с каждой стороны."""
    x1, y1, x2, y2 = rect
    return x1 + padding, y1 + padding, x2 - padding, y2 - padding
