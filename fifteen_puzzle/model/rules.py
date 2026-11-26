"""Математические правила, инварианты и генерация поля «Игры в 15»."""

import random
from typing import Optional

from fifteen_puzzle.model.board import Board
from fifteen_puzzle.model.tile import Position

#: Число случайных ходов при перемешивании собранного поля.
DEFAULT_SHUFFLE_MOVES = 120


def is_solved(board: Board) -> bool:
    """Проверить, собрана ли головоломка в каноническом порядке 1..15."""
    expected = 1
    last_pos = Position(board.size - 1, board.size - 1)
    for pos in board.positions():
        tile = board.get(pos)
        if pos == last_pos:
            return tile is None
        if tile is None or tile.number != expected:
            return False
        expected += 1
    return True


def count_inversions(board: Board) -> int:
    """Подсчитать число инверсий перестановки фишек в строчном обходе.

    Инверсией называется пара фишек ``(a, b)``, в которой ``a`` расположена
    раньше ``b``, но ``a > b``. Пустая клетка в подсчёте не участвует.
    """
    sequence = [
        tile.number
        for pos in board.positions()
        if (tile := board.get(pos)) is not None
    ]
    inversions = 0
    for i, current in enumerate(sequence):
        for following in sequence[i + 1:]:
            if current > following:
                inversions += 1
    return inversions


def is_solvable(board: Board) -> bool:
    """Проверить математическую разрешимость конфигурации поля.

    Для поля чётной размерности ``N × N`` (в частности ``4 × 4``) позиция
    разрешима тогда и только тогда, когда сумма числа инверсий и номера
    строки пустой клетки, считаемого снизу (от 1 до N), нечётна.
    Для нечётного ``N`` требуется чётное число инверсий.
    """
    inversions = count_inversions(board)
    if board.size % 2 == 1:
        return inversions % 2 == 0
    empty_row_from_bottom = board.size - board.empty_position.row
    return (inversions + empty_row_from_bottom) % 2 == 1


def manhattan_heuristic(board: Board) -> int:
    """Сумма манхэттенских расстояний всех фишек до их целевых позиций."""
    total = 0
    for pos in board.positions():
        tile = board.get(pos)
        if tile is not None:
            total += pos.manhattan_distance(tile.target_position(board.size))
    return total


def shuffle_board(
    moves: int = DEFAULT_SHUFFLE_MOVES,
    rng: Optional[random.Random] = None,
) -> Board:
    """Сгенерировать гарантированно разрешимое, но не собранное поле.

    Перемешивание выполняется серией допустимых случайных сдвигов от
    собранного состояния без немедленного отката предыдущего шага,
    что сохраняет инвариант разрешимости.
    """
    generator = rng if rng is not None else random.Random()
    board = Board.solved()
    previous_empty: Optional[Position] = None

    for _ in range(max(moves, 1)):
        candidates = [
            pos for pos in board.movable_positions()
            if pos != previous_empty
        ]
        chosen = generator.choice(candidates)
        previous_empty = board.empty_position
        board.slide(chosen)

    # Исключаем маловероятный случай возврата в собранное состояние.
    while is_solved(board):
        chosen = generator.choice(board.movable_positions())
        board.slide(chosen)

    return board
