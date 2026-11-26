"""Главное меню приложения «Игра в 15»."""

import tkinter as tk
from typing import Callable

from fifteen_puzzle.model import WINDOW_SIZE_PRESETS
from fifteen_puzzle.view.user_actions import UserActions

#: Значение переключателя, когда выбран пользовательский размер окна.
CUSTOM_SIZE = "custom"

RULES_TEXT = (
    "Головоломка «Игра в 15» представляет собой квадратное поле 4×4,\n"
    "содержащее 15 пронумерованных фишек и одну пустую клетку.\n\n"
    "Цель игры — упорядочить фишки по возрастанию от 1 до 15 слева\n"
    "направо и сверху вниз, оставив пустую клетку в правом нижнем углу.\n\n"
    "За один ход можно сдвинуть в пустую клетку любую соседнюю с ней\n"
    "по горизонтали или вертикали фишку. Фишки, стоящие на своих местах,\n"
    "подсвечиваются зелёным оттенком."
)

CONTROLS_TEXT = (
    "• Мышь — щелчок по фишке, соседней с пустой клеткой.\n"
    "• Стрелки или WASD — сдвиг фишки в соответствующем направлении.\n"
    "• Ctrl+N — начать новую игру.\n"
    "• Ctrl+R — начать текущую расстановку заново.\n"
    "• Ctrl+Z — отменить последний ход.\n"
    "• Ctrl+Q — выход из приложения."
)

ABOUT_TEXT = (
    "Приложение-головоломка «Игра в 15».\n"
    "Архитектура MVC, графический интерфейс Tkinter.\n"
    "Версия {version}."
)


class MainMenu(tk.Menu):
    """Меню «Игра», «Настройки» и «Справка»."""

    def __init__(
        self,
        root: tk.Tk,
        actions: UserActions,
        size_choice: tk.StringVar,
        open_size_dialog: Callable[[], None],
        show_info: Callable[[str, str], None],
        version: str,
    ) -> None:
        super().__init__(root)
        self._actions = actions
        self._size_choice = size_choice
        self.add_cascade(label="Игра", menu=self._game_menu())
        self.add_cascade(
            label="Настройки",
            menu=self._settings_menu(open_size_dialog),
        )
        self.add_cascade(
            label="Справка",
            menu=self._help_menu(show_info, version),
        )

    def _game_menu(self) -> tk.Menu:
        menu = tk.Menu(self, tearoff=False)
        menu.add_command(
            label="Новая игра",
            accelerator="Ctrl+N",
            command=self._actions.handle_new_game,
        )
        menu.add_command(
            label="Начать заново",
            accelerator="Ctrl+R",
            command=self._actions.handle_restart,
        )
        menu.add_command(
            label="Отменить ход",
            accelerator="Ctrl+Z",
            command=self._actions.handle_undo,
        )
        menu.add_separator()
        menu.add_command(
            label="Сбросить статистику",
            command=self._actions.handle_reset_stats,
        )
        menu.add_separator()
        menu.add_command(
            label="Выход",
            accelerator="Ctrl+Q",
            command=self._actions.handle_exit,
        )
        return menu

    def _settings_menu(
        self,
        open_size_dialog: Callable[[], None],
    ) -> tk.Menu:
        menu = tk.Menu(self, tearoff=False)
        sizes = tk.Menu(menu, tearoff=False)
        for label, size in WINDOW_SIZE_PRESETS.items():
            sizes.add_radiobutton(
                label=label,
                value=label,
                variable=self._size_choice,
                command=lambda s=size: self._actions.handle_window_size(s),
            )
        sizes.add_separator()
        sizes.add_radiobutton(
            label="Другой…",
            value=CUSTOM_SIZE,
            variable=self._size_choice,
            command=open_size_dialog,
        )
        menu.add_cascade(label="Размер окна", menu=sizes)
        return menu

    def _help_menu(
        self,
        show_info: Callable[[str, str], None],
        version: str,
    ) -> tk.Menu:
        menu = tk.Menu(self, tearoff=False)
        menu.add_command(
            label="Правила игры",
            command=lambda: show_info("Правила игры", RULES_TEXT),
        )
        menu.add_command(
            label="Управление",
            command=lambda: show_info("Управление", CONTROLS_TEXT),
        )
        menu.add_separator()
        menu.add_command(
            label="О программе",
            command=lambda: show_info(
                "О программе",
                ABOUT_TEXT.format(version=version),
            ),
        )
        return menu
