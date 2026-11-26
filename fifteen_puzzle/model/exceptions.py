"""Исключения предметной области головоломки «Игра в 15».

Все ожидаемые ошибки наследуются от ``FifteenPuzzleError``, благодаря чему
контроллер перехватывает их единообразно и уведомляет пользователя через
графический интерфейс, не допуская аварийного выхода из программы.
"""


class FifteenPuzzleError(Exception):
    """Базовое исключение приложения «Игра в 15»."""


class InvalidTileNumberError(FifteenPuzzleError):
    """Номер фишки выходит за допустимый диапазон 1..15."""

    def __init__(self, number: int, max_number: int) -> None:
        super().__init__(
            f"Номер фишки должен быть от 1 до {max_number}, получено: {number}."
        )
        self.number = number
        self.max_number = max_number


class InvalidPositionError(FifteenPuzzleError):
    """Координаты клетки выходят за пределы игрового поля."""

    def __init__(self, row: int, col: int) -> None:
        super().__init__(f"Клетка ({row}, {col}) находится вне поля.")
        self.row = row
        self.col = col


class EmptyCellClickError(FifteenPuzzleError):
    """Попытка выполнить ход по пустой клетке."""

    def __init__(self) -> None:
        super().__init__(
            "Выбрана пустая клетка. Нажмите на соседнюю с ней фишку."
        )


class InvalidMoveError(FifteenPuzzleError):
    """Выбранная фишка не граничит с пустой клеткой по горизонтали/вертикали."""

    def __init__(self, row: int, col: int) -> None:
        super().__init__(
            f"Фишку в клетке ({row + 1}, {col + 1}) нельзя переместить: "
            "она не соседствует с пустой клеткой."
        )
        self.row = row
        self.col = col


class InvalidDirectionError(FifteenPuzzleError):
    """В указанном направлении нет фишки, которую можно сдвинуть."""

    def __init__(self, direction_name: str) -> None:
        super().__init__(
            f"Невозможно выполнить сдвиг «{direction_name}»: "
            "в этом направлении край поля."
        )
        self.direction_name = direction_name


class GameAlreadySolvedError(FifteenPuzzleError):
    """Попытка изменить поле после того, как головоломка уже решена."""

    def __init__(self) -> None:
        super().__init__("Головоломка уже решена. Начните новую игру.")


class UnsolvableBoardError(FifteenPuzzleError):
    """Конфигурация поля математически не имеет решения."""

    def __init__(self) -> None:
        super().__init__(
            "Заданная расстановка фишек неразрешима "
            "(нарушен инвариант чётности перестановки)."
        )


class InvalidTileSetError(FifteenPuzzleError):
    """Матрица поля имеет неверный размер или некорректный набор фишек."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class NoMovesToUndoError(FifteenPuzzleError):
    """Попытка отменить ход при пустой истории ходов."""

    def __init__(self) -> None:
        super().__init__("Нет ходов для отмены.")


class InvalidWindowSizeError(FifteenPuzzleError):
    """Некорректный размер окна, заданный пользователем."""
