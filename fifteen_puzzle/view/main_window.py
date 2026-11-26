"""Главное окно приложения — реализация ``GameView`` на Tkinter."""

import logging
import tkinter as tk
from tkinter import messagebox
from types import TracebackType
from typing import Optional

from fifteen_puzzle import __version__
from fifteen_puzzle.controller import ViewState
from fifteen_puzzle.model import WINDOW_SIZE_PRESETS, Direction, WindowSize
from fifteen_puzzle.view import theme
from fifteen_puzzle.view.board_canvas import BoardCanvas
from fifteen_puzzle.view.menu import CUSTOM_SIZE, MainMenu
from fifteen_puzzle.view.size_dialog import WindowSizeDialog
from fifteen_puzzle.view.user_actions import UserActions

logger = logging.getLogger(__name__)

TITLE = "Игра в 15"

#: Соответствие клавиш управления направлениям сдвига фишек.
_DIRECTION_KEYS: dict[str, Direction] = {
    "<Up>": Direction.UP,
    "<Down>": Direction.DOWN,
    "<Left>": Direction.LEFT,
    "<Right>": Direction.RIGHT,
    "<w>": Direction.UP,
    "<s>": Direction.DOWN,
    "<a>": Direction.LEFT,
    "<d>": Direction.RIGHT,
}


class MainWindow:
    """Главное окно: меню, строка состояния, масштабируемое поле, статистика."""

    def __init__(self, root: tk.Tk) -> None:
        self._root = root
        self._root.title(TITLE)
        self._root.configure(background=theme.BACKGROUND)
        self._root.minsize(WindowSize.MIN_WIDTH, WindowSize.MIN_HEIGHT)
        self._root.maxsize(WindowSize.MAX_WIDTH, WindowSize.MAX_HEIGHT)
        # Глобальный перехватчик исключений tkinter: непредвиденная ошибка
        # логируется и показывается пользователю без завершения программы.
        self._root.report_callback_exception = self._on_unexpected_error
        self._size_choice = tk.StringVar()
        self._actions: Optional[UserActions] = None
        self._status = self._label(theme.STATUS_FONT, theme.TEXT)
        self._board: Optional[BoardCanvas] = None
        self._stats = self._label(theme.STATS_FONT, theme.MUTED_TEXT)

    def attach(self, actions: UserActions) -> None:
        """Подключить обработчики контроллера и построить виджеты окна."""
        self._actions = actions
        self._root.config(
            menu=MainMenu(
                self._root,
                actions,
                self._size_choice,
                open_size_dialog=self._open_size_dialog,
                show_info=self.show_message,
                version=__version__,
            )
        )
        # Панель статистики упаковывается до холста, чтобы при уменьшении
        # окна растягиваемое поле не вытесняло её за пределы экрана.
        self._status.pack(side=tk.TOP, pady=(12, 2))
        self._stats.pack(side=tk.BOTTOM, pady=(2, 12))
        self._board = BoardCanvas(self._root, actions.handle_cell_click)
        self._board.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self._bind_shortcuts(actions)
        self._root.protocol("WM_DELETE_WINDOW", actions.handle_exit)

    def run(self) -> None:
        """Запустить главный цикл обработки событий Tkinter."""
        self._root.mainloop()

    # --- реализация протокола GameView -----------------------------------

    def render(self, state: ViewState) -> None:
        self._status.configure(text=state.status)
        self._stats.configure(text=state.stats)
        if self._board is not None:
            self._board.show(state)

    def show_message(self, title: str, text: str) -> None:
        messagebox.showinfo(title, text, parent=self._root)

    def show_error(self, text: str) -> None:
        messagebox.showwarning("Ошибка", text, parent=self._root)

    def apply_window_size(self, size: WindowSize) -> None:
        self._root.geometry(size.as_geometry())
        self._size_choice.set(_preset_label(size))

    def close(self) -> None:
        self._root.destroy()

    # --- вспомогательные методы ------------------------------------------

    def _label(self, font: tuple, color: str) -> tk.Label:
        return tk.Label(
            self._root,
            font=font,
            foreground=color,
            background=theme.BACKGROUND,
        )

    def _bind_shortcuts(self, actions: UserActions) -> None:
        """Привязать горячие клавиши меню и клавиатурного управления."""
        self._root.bind("<Control-n>", lambda _e: actions.handle_new_game())
        self._root.bind("<Control-r>", lambda _e: actions.handle_restart())
        self._root.bind("<Control-z>", lambda _e: actions.handle_undo())
        self._root.bind("<Control-q>", lambda _e: actions.handle_exit())
        for key, direction in _DIRECTION_KEYS.items():
            self._root.bind(
                key,
                lambda _e, d=direction: actions.handle_direction(d),
            )

    def _open_size_dialog(self) -> None:
        if self._actions is None:
            return
        # До подтверждения ввода в меню остаётся отмечен текущий размер.
        self._size_choice.set(_preset_label(self._actions.window_size))
        WindowSizeDialog(
            self._root,
            self._actions.window_size,
            self._actions.handle_custom_window_size,
        )

    def _on_unexpected_error(
        self,
        exc_type: type[BaseException],
        exc_value: BaseException,
        exc_tb: Optional[TracebackType],
    ) -> None:
        logger.error(
            "Непредвиденная ошибка в интерфейсе",
            exc_info=(exc_type, exc_value, exc_tb),
        )
        messagebox.showerror(
            "Непредвиденная ошибка",
            f"Произошла ошибка: {exc_value}\n"
            "Приложение продолжит работу.",
            parent=self._root,
        )


def _preset_label(size: WindowSize) -> str:
    """Название готового пресета или ``CUSTOM_SIZE`` для произвольного."""
    for label, preset in WINDOW_SIZE_PRESETS.items():
        if preset == size:
            return label
    return CUSTOM_SIZE
