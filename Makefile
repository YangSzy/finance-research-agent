.PHONY: help install test run clean lint format example setup

help:
	@echo "finance-research-agent - Available Commands"
	@echo "=============================================="
	@echo ""
	@echo "Setup and Installation:"
	@echo "  make install        Install all dependencies"
	@echo "  make setup          Copy .env.example to .env"
	@echo ""
	@echo "Running the Agent:"
	@echo "  make example        Run example workflow"
	@echo "  make run            Run the agent (requires TOPIC env var)"
	@echo ""
	@echo "Testing and Quality:"
	@echo "  make test           Run unit tests"
	@echo "  make lint           Check code style (if pylint installed)"
	@echo "  make format         Format code (if black installed)"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean          Remove cache and log files"
	@echo "  make logs           Show recent log entries"
	@echo "  make help           Show this help message"
	@echo ""
	@echo "Examples:"
	@echo "  make install                    # Install dependencies"
	@echo "  make setup                      # Setup environment"
	@echo "  make example                    # Run example"
	@echo "  TOPIC='Apple Inc' make run      # Research Apple"

install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	@echo "Dependencies installed successfully!"

setup:
	@if [ ! -f .env ]; then \
		echo "Creating .env from template..."; \
		cp .env.example .env; \
		echo ".env created. Please edit with your credentials."; \
	else \
		echo ".env already exists."; \
	fi

test:
	@echo "Running unit tests..."
	python -m unittest test_agent.py -v

test-coverage:
	@echo "Running tests with coverage..."
	python -m pytest test_agent.py --cov=. --cov-report=html
	@echo "Coverage report generated in htmlcov/index.html"

example:
	@echo "Running example workflow..."
	python example.py

run:
	@if [ -z "$(TOPIC)" ]; then \
		echo "Error: TOPIC not set. Usage: TOPIC='Your topic' make run"; \
		exit 1; \
	fi
	@echo "Running research for: $(TOPIC)"
	python main.py "$(TOPIC)"

run-with-email:
	@if [ -z "$(TOPIC)" ] || [ -z "$(EMAIL)" ]; then \
		echo "Error: TOPIC and EMAIL required. Usage: TOPIC='Your topic' EMAIL='user@example.com' make run-with-email"; \
		exit 1; \
	fi
	@echo "Running research for: $(TOPIC)"
	@echo "Sending to: $(EMAIL)"
	python main.py "$(TOPIC)" --email $(EMAIL)

lint:
	@if command -v pylint &> /dev/null; then \
		echo "Linting Python files..."; \
		pylint *.py --disable=missing-docstring --disable=line-too-long; \
	else \
		echo "pylint not installed. Install with: pip install pylint"; \
	fi

format:
	@if command -v black &> /dev/null; then \
		echo "Formatting Python files..."; \
		black *.py; \
		echo "Formatting complete!"; \
	else \
		echo "black not installed. Install with: pip install black"; \
	fi

clean:
	@echo "Cleaning up..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
	rm -f .coverage
	rm -rf htmlcov/
	rm -f example_results.json
	@echo "Cleanup complete!"

logs:
	@if [ -f financial_agent.log ]; then \
		echo "Recent log entries:"; \
		tail -n 50 financial_agent.log; \
	else \
		echo "No log file found."; \
	fi

logs-clear:
	@rm -f financial_agent.log
	@echo "Log file cleared."

info:
	@echo "Project Information:"
	@echo "===================="
	@echo "Name: finance-research-agent"
	@echo "Version: 1.0.0"
	@echo "Python Version: 3.8+"
	@echo "Main Entry Point: main.py"
	@echo "Tests: test_agent.py"
	@echo "Documentation: README.md, SETUP.md"
	@echo ""
	@echo "Quick Start:"
	@echo "1. make install"
	@echo "2. make setup"
	@echo "3. Edit .env with your credentials"
	@echo "4. TOPIC='Apple Inc' make run"

# Phony targets that don't create files
.PHONY: all
