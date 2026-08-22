.PHONY: install ingest transform pipeline explore test

DATE_REQUIRED = @test -n "$(DATE)" || (echo "DATE est requis, exemple : make $@ DATE=2026-08-20" >&2; exit 2)

install:
	uv sync

ingest:
	$(DATE_REQUIRED)
	uv run gridscope ingest --date "$(DATE)"

transform:
	$(DATE_REQUIRED)
	uv run gridscope transform --date "$(DATE)"

pipeline:
	$(DATE_REQUIRED)
	uv run gridscope pipeline --date "$(DATE)"

explore:
	uv run gridscope explore

test:
	uv run pytest
