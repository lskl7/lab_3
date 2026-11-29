PYTHON ?= python

.PHONY: run

run: ## Запустить приложение «Игра в 15»
	$(PYTHON) -m fifteen_puzzle
