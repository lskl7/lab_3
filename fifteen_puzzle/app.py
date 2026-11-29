import tkinter as tk

from fifteen_puzzle.controller import GameController
from fifteen_puzzle.model import GameSession
from fifteen_puzzle.view import MainWindow


def run() -> None:
    window = MainWindow(tk.Tk())
    controller = GameController(GameSession(), window)
    window.attach(controller)
    controller.start()
    window.run()
