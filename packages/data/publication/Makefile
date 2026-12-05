.DEFAULT_GOAL := help

.PHONY: help sync download graph stats export clean-corpus clean

DEPTH ?= 2

help:
	@echo "Corpus:  .metadata/publications.csv -> pdf/<year>/ (download.py)"
	@echo "         pdf -> tei -> md conversion already run; outputs in"
	@echo "         tei/<year>/ and md/<year>/"
	@echo "Graph:   .metadata/publications.csv -> publication.db"
	@echo ""
	@echo "  make sync           install Python deps (uv sync)"
	@echo "  make download       fetch PDFs into pdf/<year>/"
	@echo "  make graph          build citation graph (DEPTH=2)"
	@echo "  make stats          print graph statistics"
	@echo "  make export         write graph.json for the landing page"
	@echo "  make clean-corpus   remove generated tei/ + md/ output"
	@echo "  make clean          remove publication.db"

sync:
	uv sync

download:
	uv run download.py

# Seeds (.metadata/publications.csv) -> references -> references-of-references
graph:
	uv run build_graph.py build --depth $(DEPTH)

# Summary statistics from publication.db
stats:
	uv run build_graph.py stats

# Export graph.json consumed by packages/landing
export:
	uv run build_graph.py export

# Drop generated corpus output (tei/ + md/); pdf/ is kept
clean-corpus:
	rm -f tei/*/*.tei.xml md/*/*.md

# Drop the generated database
clean:
	rm -f publication.db
