PYTHON = .venv/bin/python

db-start:
	docker compose up -d

db-stop:
	docker compose down

db-migrate:
	$(PYTHON) -m rag_docs_search.storage.migrate

pipeline:
	$(PYTHON) -m rag_docs_search.pipeline

private-pipeline:
	ENV=private $(PYTHON) -m rag_docs_search.pipeline

