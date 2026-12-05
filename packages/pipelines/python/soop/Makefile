.DEFAULT_GOAL := help

.PHONY: help sync test features train clean

help:
	@echo "soop — SOOP (ds004889) lesion-mask → NIHSS/mRS outcome pipeline"
	@echo ""
	@echo "  make sync       install Python deps (uv sync)"
	@echo "  make test       pytest (synthetic-mask unit tests)"
	@echo "  make features   build subject feature table -> features.csv"
	@echo "  make train      cross-validated NIHSS + mRS benchmarks"
	@echo "  make clean      remove features.csv + caches"

sync:
	uv sync

test:
	uv run pytest -q

features:
	uv run soop features --out features.csv
	@echo "wrote features.csv ($(head -1 features.csv | tr ',' '\n' | wc -l | tr -d ' ') cols)"

train:
	uv run soop train

clean:
	rm -f features.csv
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache
