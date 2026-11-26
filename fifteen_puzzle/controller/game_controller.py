"""Контроллер головоломки «Игра в 15»."""

from typing import Optional

from fifteen_puzzle.controller.view_protocol import GameView
from fifteen_puzzle.controller.view_state import Cells, ViewState
from fifteen_puzzle.model import (
    DEFAULT_WINDOW_SIZE,
    TILE_COUNT,
    Direction,
    FifteenPuzzleError,
    Game,
    GameSession,
    GameStatus,
    Position,
    Tile,
    WindowSize,
)

VICTORY_TITLE = "Победа!"


def _tile_label(tile: Optional[Tile]) -> str:
    """Текстовая подпись фишки или пустая строка для свободной клетки."""
    return tile.label if tile is not None else ""


def _moves_word(count: int) -> str:
    """Склонение слова «ход» для русского интерфейса."""
    remainder_100 = count % 100
    remainder_10 = count % 10
    if 11 <= remainder_100 <= 14:
        return "ходов"
    if remainder_10 == 1:
        return "ход"
    if 2 <= remainder_10 <= 4:
        return "хода"
    return "ходов"


class GameController:
    """Обрабатывает действия пользователя и связывает модель с представлением.

    Все ожидаемые ошибки предметной области (``FifteenPuzzleError``)
    перехватываются внутри обработчиков и отображаются пользователю через
    ``GameView.show_error``, поэтому работа программы не прерывается.
    """

    def __init__(
        self,
        session: GameSession,
        view: GameView,
        window_size: WindowSize = DEFAULT_WINDOW_SIZE,
    ) -> None:
        self._session = session
        self._view = view
        self._window_size = window_size

    @property
    def window_size(self) -> WindowSize:
        """Текущий размер главного окна."""
        return self._window_size

    def start(self) -> None:
        """Инициализировать размер окна и отобразить начальное поле."""
        self._view.apply_window_size(self._window_size)
        self._refresh()

    def handle_cell_click(self, row: int, col: int) -> None:
        """Обработать щелчок по клетке ``(row, col)``."""
        try:
            self._session.make_move(Position(row, col))
        except FifteenPuzzleError as error:
            self._view.show_error(str(error))
            return
        self._after_move()

    def handle_direction(self, direction: Direction) -> None:
        """Обработать сдвиг фишки клавишами-стрелками или WASD."""
        try:
            self._session.make_direction_move(direction)
        except FifteenPuzzleError as error:
            self._view.show_error(str(error))
            return
        self._after_move()

    def handle_undo(self) -> None:
        """Отменить последний ход."""
        try:
            self._session.undo()
        except FifteenPuzzleError as error:
            self._view.show_error(str(error))
            return
        self._refresh()

    def handle_restart(self) -> None:
        """Начать текущую расстановку заново."""
        self._session.restart_puzzle()
        self._refresh()

    def handle_new_game(self) -> None:
        """Сгенерировать новую партию с сохранением статистики."""
        self._session.new_game()
        self._refresh()

    def handle_reset_stats(self) -> None:
        """Обнулить статистику рекордов и начать новую игру."""
        self._session.reset_statistics()
        self._refresh()

    def handle_window_size(self, size: WindowSize) -> None:
        """Применить выбранный готовый размер окна."""
        self._window_size = size
        self._view.apply_window_size(size)

    def handle_custom_window_size(self, width: str, height: str) -> bool:
        """Проверить и применить размер окна, введённый вручную.

        :returns: ``True``, если размер корректен и применён.
        """
        try:
            size = WindowSize.parse(width, height)
        except FifteenPuzzleError as error:
            self._view.show_error(str(error))
            return False
        self.handle_window_size(size)
        return True

    def handle_exit(self) -> None:
        """Завершить работу приложения."""
        self._view.close()

    def _after_move(self) -> None:
        """Обновить интерфейс после хода и поздравить при победе."""
        self._refresh()
        game = self._session.game
        if game.is_solved:
            moves = game.moves_count
            self._view.show_message(
                VICTORY_TITLE,
                f"Головоломка решена за {moves} {_moves_word(moves)}!",
            )

    def _refresh(self) -> None:
        """Передать представлению актуальный снимок состояния."""
        self._view.render(self._build_state())

    def _build_state(self) -> ViewState:
        """Сформировать неизменяемый снимок состояния для представления."""
        game = self._session.game
        return ViewState(
            cells=self._cells(game),
            in_place=game.correct_positions(),
            movable=frozenset(game.board.movable_positions()),
            locked=game.is_solved,
            can_undo=game.can_undo,
            status=self._status_text(),
            stats=self._stats_text(),
        )

    @staticmethod
    def _cells(game: Game) -> Cells:
        """Преобразовать поле в матрицу строк для отрисовки."""
        board = game.board
        indices = range(board.size)
        return tuple(
            tuple(_tile_label(board.get(Position(r, c))) for c in indices)
            for r in indices
        )

    def _status_text(self) -> str:
        """Текст верхней строки состояния."""
        game = self._session.game
        moves = game.moves_count
        if game.status is GameStatus.SOLVED:
            return f"Собрано за {moves} {_moves_word(moves)}!"
        in_place_count = len(game.correct_positions())
        return (
            f"Ходов: {moves}    |    "
            f"На месте: {in_place_count}/{TILE_COUNT}"
        )

    def _stats_text(self) -> str:
        """Текст нижней панели статистики."""
        stats = self._session.stats
        best = "—" if stats.best_moves is None else str(stats.best_moves)
        return f"Решено: {stats.games_solved}    |    Лучший результат: {best}"
