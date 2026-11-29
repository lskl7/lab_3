import logging
import sys

from fifteen_puzzle.app import run


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    try:
        run()
    except KeyboardInterrupt:
        return 0
    except Exception:
        logging.exception("Не удалось запустить приложение «Игра в 15»")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
