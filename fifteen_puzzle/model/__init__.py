"""Доменная модель головоломки «Игра в 15»."""

from fifteen_puzzle.model.board import Board
from fifteen_puzzle.model.exceptions import (
    EmptyCellClickError,
    FifteenPuzzleError,
    GameAlreadySolvedError,
    InvalidDirectionError,
    InvalidMoveError,
    InvalidPositionError,
    InvalidTileNumberError,
    InvalidTileSetError,
    InvalidWindowSizeError,
    NoMovesToUndoError,
    UnsolvableBoardError,
)
from fifteen_puzzle.model.game import Game, GameStatus, Move
from fifteen_puzzle.model.rules import (
    DEFAULT_SHUFFLE_MOVES,
    count_inversions,
    is_solvable,
    is_solved,
    manhattan_heuristic,
    shuffle_board,
)
from fifteen_puzzle.model.session import GameSession, Statistics
from fifteen_puzzle.model.tile import (
    BOARD_SIZE,
    TILE_COUNT,
    Direction,
    Position,
    Tile,
)
from fifteen_puzzle.model.window_size import (
    DEFAULT_WINDOW_SIZE,
    WINDOW_SIZE_PRESETS,
    WindowSize,
)

__all__ = [
    "BOARD_SIZE",
    "DEFAULT_SHUFFLE_MOVES",
    "DEFAULT_WINDOW_SIZE",
    "TILE_COUNT",
    "WINDOW_SIZE_PRESETS",
    "Board",
    "Direction",
    "EmptyCellClickError",
    "FifteenPuzzleError",
    "Game",
    "GameAlreadySolvedError",
    "GameSession",
    "GameStatus",
    "InvalidDirectionError",
    "InvalidMoveError",
    "InvalidPositionError",
    "InvalidTileNumberError",
    "InvalidTileSetError",
    "InvalidWindowSizeError",
    "Move",
    "NoMovesToUndoError",
    "Position",
    "Statistics",
    "Tile",
    "UnsolvableBoardError",
    "WindowSize",
    "count_inversions",
    "is_solvable",
    "is_solved",
    "manhattan_heuristic",
    "shuffle_board",
]
