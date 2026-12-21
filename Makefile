# Common tasks. Run from the repo root.
.PHONY: install dev-api dev-web test lint build deploy seed

install:
	cd web && npm ci
	python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt

seed:            ## load a demo goal + sample runs into the local store
	cd backend && ../.venv/bin/python -m app.seed

dev-api:         ## API on http://localhost:8787 (uses your AWS credentials for Bedrock)
	cd backend && ../.venv/bin/python -m app.local_server

dev-web:         ## web app on http://localhost:3000 (proxies /api to the API)
	cd web && npm start

test:
	cd backend && ../.venv/bin/python -m pytest -q
	cd web && npm test

lint:
	cd web && npm run lint

build:           ## web bundle into backend/static, then the Lambda package
	cd web && npm run build
	sam build

deploy: build    ## first time: sam deploy --guided
	sam deploy
