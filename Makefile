# muninn -- Makefile
#
# muninn is set up, tested and run on Windows, from Git Bash (Parallels VM for
# development, the Lenovo in production). The Mac terminal is for collaboration:
# patches, commit hash, filesdump. The Mac needs no venv.

# --- Variables ---
VENV_DIR     = .venv-win
VENV_BIN     = $(VENV_DIR)/Scripts
PYTHON       = py -3
REQUIREMENTS = requirements.txt

# SIDE is the terminal make runs in: windows (Git Bash) or mac. GNU make sets
# OS=Windows_NT on Windows, also inside Git Bash.
ifeq ($(OS),Windows_NT)
    SIDE = windows
else
    SIDE = mac
endif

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
.PHONY: windows-only mac-only
.PHONY: showtree gentree filesdump filesdump-detailed

all: setup

# --- Which terminal a target runs in ---
# A target that runs only in one terminal lists windows-only or mac-only as its
# FIRST prerequisite. In the other terminal the guard stops it before anything else
# runs and says where it belongs. make help reads the same prerequisites to list
# only the targets for this terminal. Targets without a guard run in both terminals.
windows-only:
	@test "$(SIDE)" = windows || { echo "make $(MAKECMDGOALS) runs in the Windows terminal (Git Bash), not in the Mac terminal."; exit 1; }

mac-only:
	@test "$(SIDE)" = mac || { echo "make $(MAKECMDGOALS) runs in the Mac terminal, not in the Windows terminal (Git Bash)."; exit 1; }

# --- Virtual Environment & Setup ---

$(VENV_ACTIVATE):
	$(PYTHON) -m venv $(VENV_DIR)

$(SETUP_STAMP): $(VENV_ACTIVATE) $(REQUIREMENTS) pyproject.toml
	@echo "--- Installing dependencies ($(REQUIREMENTS)) ---"
	$(PIP) install -r $(REQUIREMENTS)
	@echo "--- Installing project in editable mode ---"
	$(PIP) install -e .
	@echo "--- Installing Playwright's ffmpeg, which writes the video (one-time download) ---"
	$(RUN) -m playwright install ffmpeg
	@echo "--- Setup complete ---"
	@touch $(SETUP_STAMP)

setup: windows-only $(SETUP_STAMP) ## Create venv and install dependencies

# --- Testing ---

test: windows-only $(SETUP_STAMP) ## Run all tests (quiet mode)
	$(RUN) -m pytest -q

test-verbose: windows-only $(SETUP_STAMP) ## Run tests with verbose output
	$(RUN) -m pytest -v -s

# --- Utilities ---

# Leaves tmp/ alone: tmp/applied-patches/ is the log of applied patches.
clean: windows-only ## Remove venv and cache files
	rm -rf $(VENV_DIR) .pytest_cache
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
	find . -name "*.egg-info" -type d -prune -exec rm -rf {} +

# Leaves out the targets whose prerequisites name the other terminal's guard.
help: ## Show this help message (only the targets for this terminal)
	@echo "You are in the $(if $(filter windows,$(SIDE)),Windows terminal (Git Bash),Mac terminal)."
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -v -E '^[a-zA-Z0-9_-]+:[^#]*$(if $(filter windows,$(SIDE)),mac-only,windows-only)' | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# --- Collaboration ---
patch: mac-only ## Apply all *.patch files in the repo root, then move them to tmp/applied-patches/
	@ls *.patch >/dev/null 2>&1 || { echo "No *.patch files in the repo root"; exit 1; }
	git apply --check *.patch
	git apply *.patch
	@mkdir -p tmp/applied-patches
	mv *.patch tmp/applied-patches/

commit-hash: mac-only ## Copy the current commit hash to the clipboard, for the start of a session
	@printf 'Commit hash: `%s`' "$$(git rev-parse --short HEAD)" | pbcopy
	@echo "Commit hash copied to clipboard"

# --- Project Documentation ---

showtree: mac-only ## Show project directory structure (needs `tree`)
	@tree -I ".venv|.venv-win|__pycache__|tmp|*.egg-info|.git|*.jpg|*_rejected.*|bak|*-private" -L 3

gentree: mac-only ## Save tree to tmp/project_tree.txt (needs `tree`)
	@mkdir -p tmp
	@tree -I ".venv|.venv-win|__pycache__|tmp|*.egg-info|.git|*.jpg|*_rejected.*|bak|*-private" > tmp/project_tree.txt
	@echo "Project tree saved to tmp/project_tree.txt"

filesdump: mac-only gentree ## Create context dump for LLMs
	@echo "--- Generating filesdump ---"
	python3 tools/concat_files.py manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"

filesdump-detailed: mac-only gentree ## Create context dump for LLMs with per-file size details
	@echo "--- Generating filesdump ---"
	python3 tools/concat_files.py --detailed --sort manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"
