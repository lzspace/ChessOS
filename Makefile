.PHONY: dev test build

dev:
	./scripts/dev.sh

test:
	PYTHONPATH=backend .venv/bin/python -m pytest backend/tests -q

build:
	npm --prefix web run build
