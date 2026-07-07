.PHONY: install
install:
	python -m pip install poetry==1.8.2
	poetry install

.PHONY: test
test:
	poetry run pytest

.PHONY: serp
serp:
	@if [ -z "$(QUERY)" ]; then \
		echo "Error: QUERY is required. Use make serp QUERY='X'"; \
		exit 1; \
	else \
		poetry run talordata-google-play-serp --query="$(QUERY)" --output=play_items.csv --format=csv; \
	fi
