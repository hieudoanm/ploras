.DEFAULT_GOAL := help

.PHONY: help sync test features train notebook clean

help:
	@echo "arc — ARC (ds004884) lesion-mask → WAB outcome pipeline"
	@echo ""
	@echo "  make sync       install Python deps (uv sync)"
	@echo "  make test       pytest (synthetic-mask unit tests)"
	@echo "  make features   build subject feature table -> features.csv"
	@echo "  make train      cross-validated WAB-AQ + wab_type benchmarks"
	@echo "  make notebook   execute notebooks/paper.ipynb in place"
	@echo "  make clean      remove features.csv + caches"

sync:
	uv sync

test:
	uv run pytest -q

features:
	uv run arc features --out features.csv
	@echo "wrote features.csv ($(head -1 features.csv | tr ',' '\n' | wc -l | tr -d ' ') cols)"

train:
	uv run arc train

notebook:
	uv run --with nbconvert jupyter nbconvert --to notebook --execute --inplace notebooks/paper.ipynb

clean:
	rm -f features.csv
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache
