.PHONY: graph stats clean

# Build the citation graph (seeds -> references -> references-of-references)
graph:
	uv run build_graph.py build --depth 2

# Summary statistics from publication.db
stats:
	uv run build_graph.py stats

# Drop the generated database
clean:
	rm -f publication.db
