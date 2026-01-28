.PHONY: help start stop restart logs shell clean

help:
	@echo "RD4 Integration Development Commands"
	@echo ""
	@echo "  make start    - Start Home Assistant development container"
	@echo "  make stop     - Stop Home Assistant development container"
	@echo "  make restart  - Restart Home Assistant development container"
	@echo "  make logs     - Show Home Assistant logs"
	@echo "  make shell    - Open shell in Home Assistant container"
	@echo "  make clean    - Remove all generated files and containers"
	@echo ""
	@echo "After starting, access Home Assistant at: http://localhost:8123"

start:
	@echo "Starting Home Assistant development environment..."
	docker compose up -d
	@echo ""
	@echo "Home Assistant is starting up..."
	@echo "Access it at: http://localhost:8123"
	@echo ""
	@echo "To view logs: make logs"

stop:
	@echo "Stopping Home Assistant..."
	docker compose down

restart:
	@echo "Restarting Home Assistant..."
	docker compose restart
	@echo ""
	@echo "Home Assistant is restarting..."
	@echo "This will reload the RD4 integration with your latest changes."

logs:
	docker compose logs -f homeassistant

shell:
	docker compose exec homeassistant /bin/bash

clean:
	docker compose down -v
	rm -rf config/.storage
	rm -rf config/home-assistant_v2.db
	rm -rf config/home-assistant.log
	@echo "Cleaned up development environment"
