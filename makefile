

all:
	poetry check
# 	poetry run pytest
	poetry run ruff format --check .
	poetry run ruff check .
# 	poetry run mypy .