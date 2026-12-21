# muninn -- Makefile
#
# macOS only: development, tests and the filesdump run on the Mac. muninn itself
# runs on Windows (Parallels VM for testing, the Lenovo in production) without make.

# --- Variables ---
VENV_DIR     = .venv
VENV_BIN     = $(VENV_DIR)/bin
PYTHON       = python3
REQUIREMENTS = requirements.txt

# --- Derived variables ---
VENV_ACTIVATE = $(VENV_BIN)/activate
ACTIVATE      = . $(VENV_ACTIVATE)
PIP           = $(ACTIVATE) && pip
RUN           = $(ACTIVATE) && python
SETUP_STAMP   = $(VENV_DIR)/.setup_stamp

# --- Phony targets ---
.PHONY: all setup
.PHONY: test test-verbose
.PHONY: patch commit-hash
.PHONY: clean help
.PHONY: showtree gentree filesdump filesdump-detailed

all: setup

# --- Virtual Environment & Setup ---

$(VENV_ACTIVATE):
	$(PYTHON) -m venv $(VENV_DIR)

$(SETUP_STAMP): $(VENV_ACTIVATE) $(REQUIREMENTS) pyproject.toml
	@echo "--- Installing dependencies ($(REQUIREMENTS)) ---"
	$(PIP) install -r $(REQUIREMENTS)
	@echo "--- Installing project in editable mode ---"
	$(PIP) install -e .
	@echo "--- Installing Playwright's Chromium (one-time download) ---"
	$(RUN) -m playwright install chromium
	@echo "--- Setup complete ---"
	@touch $(SETUP_STAMP)

setup: $(SETUP_STAMP) ## Create venv and install dependencies

# --- Testing ---

test: $(SETUP_STAMP) ## Run all tests (quiet mode)
	$(RUN) -m pytest -q

test-verbose: $(SETUP_STAMP) ## Run tests with verbose output
	$(RUN) -m pytest -v -s

# --- Utilities ---

clean: ## Remove venv, cache, and tmp files
	rm -rf $(VENV_DIR) .pytest_cache tmp
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
	find . -name "*.egg-info" -type d -prune -exec rm -rf {} +

help: ## Show this help message
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# --- Collaboration ---
patch: ## Apply all *.patch files in the repo root, then move them to tmp/applied-patches/
	@ls *.patch >/dev/null 2>&1 || { echo "No *.patch files in the repo root"; exit 1; }
	git apply --check *.patch
	git apply *.patch
	@mkdir -p tmp/applied-patches
	mv *.patch tmp/applied-patches/

commit-hash: ## Copy the current commit hash to the clipboard, for the start of a session
	@printf 'Commit hash: `%s`' "$$(git rev-parse --short HEAD)" | pbcopy
	@echo "Commit hash copied to clipboard"

# --- Project Documentation ---

showtree: ## Show project directory structure (needs `tree`)
	@tree -I ".venv|.venv-win|__pycache__|tmp|*.egg-info|.git|*.jpg|*_rejected.*|bak|*-private" -L 3

gentree: ## Save tree to tmp/project_tree.txt (needs `tree`)
	@mkdir -p tmp
	@tree -I ".venv|.venv-win|__pycache__|tmp|*.egg-info|.git|*.jpg|*_rejected.*|bak|*-private" > tmp/project_tree.txt
	@echo "Project tree saved to tmp/project_tree.txt"

filesdump: gentree ## Create context dump for LLMs
	@echo "--- Generating filesdump ---"
	$(RUN) tools/concat_files.py manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"

filesdump-detailed: gentree ## Create context dump for LLMs with per-file size details
	@echo "--- Generating filesdump ---"
	$(RUN) tools/concat_files.py --detailed --sort manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"
