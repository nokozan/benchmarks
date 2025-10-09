.PHONY: up down logs ps smoke load api-only streaming-only


# Full integrated pipeline (API + Broker + Consumer)
up:
	docker compose --profile api --profile streaming --profile consumer up -d --build


# Tear down everything
down:
	docker compose down -v


logs:
	docker compose logs -f --tail=200


ps:
	docker compose ps


# Quick smoke test: send a few requests
smoke:
	curl -s -XPOST http://localhost:8080/ingest -H 'content-type: application/json' -d '{"n":1,"payload":"hello"}' | jq .
	curl -s -XPOST http://localhost:8080/ingest -H 'content-type: application/json' -d '{"n":100,"payload":"world"}' | jq .


# API-only benchmark (Option A from C): start API + Rabbit (no consumer)
api-only:
	docker compose --profile api --profile streaming up -d --build


# Streaming-only benchmark (Option B from C): start Rabbit + Consumer (no API)
streaming-only:
	docker compose --profile streaming --profile consumer up -d --build


# Run the optional k6 load (requires API running)
load:
	docker compose --profile load up --abort-on-container-exit --renew-anon-volumes