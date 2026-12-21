# muninn -- Makefile
#
# Cross-platform: macOS (native .venv) and Windows (native .venv-win, run from an
# MSYS2 / Git-Bash shell). GNU make sets OS=Windows_NT on Windows -- including
# inside MSYS2 -- so the block below flips only the things that actually differ:
# the venv dir, its bin/Scripts subdir, the Python launcher, and the reqs file;
# and SIDE, the terminal make runs in: vm (Git Bash in the VM) or mac.
#
# All targets and recipes are shared; coreutils (touch/rm/find/grep/awk) come
# from the POSIX shell on both sides.
#
# Note: on Windows, PYTHON = `py -3` so the venv is built by NATIVE Windows
# Python (required for PyXLL), not MSYS2's python. Override if needed, e.g.:
#   make setup PYTHON=python

# --- OS-specific variables ---
ifeq ($(OS),Windows_NT)
    VENV_DIR     = .venv-win
    VENV_BIN     = $(VENV_DIR)/Scripts
    PYTHON       = py -3
    REQUIREMENTS = requirements-win.txt
    SIDE         = vm
else
    VENV_DIR     = .venv
    VENV_BIN     = $(VENV_DIR)/bin
    PYTHON       = python3
    REQUIREMENTS = requirements.txt
    SIDE         = mac
endif

# --- Derived variables (shared) ---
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
.PHONY: vm-only mac-only
.PHONY: showtree gentree filesdump filesdump-detailed

all: setup

# --- Which terminal a target runs in ---
# A target that runs only in one terminal lists vm-only or mac-only as its FIRST
# prerequisite. In the other terminal the guard stops it before anything else
# runs (no backup, no venv setup) and says where it belongs. make help reads the
# same prerequisites to list only the targets for this terminal. Targets without
# a guard run in both terminals.
vm-only:
	@test "$(SIDE)" = vm || { echo "make $(MAKECMDGOALS) runs in the VM terminal (Git Bash), not in the Mac terminal."; exit 1; }

mac-only:
	@test "$(SIDE)" = mac || { echo "make $(MAKECMDGOALS) runs in the Mac terminal, not in the VM terminal (Git Bash)."; exit 1; }

# --- Virtual Environment & Setup ---

$(VENV_ACTIVATE):
	$(PYTHON) -m venv $(VENV_DIR)

$(SETUP_STAMP): $(VENV_ACTIVATE) $(REQUIREMENTS) pyproject.toml
	@echo "--- Installing dependencies ($(REQUIREMENTS)) ---"
	$(PIP) install -r $(REQUIREMENTS)
	@echo "--- Installing project in editable mode ---"
	$(PIP) install -e .
	@echo "--- Setup complete ---"
	@touch $(SETUP_STAMP)

setup: $(SETUP_STAMP) ## Create venv and install dependencies

# --- Testing ---

test: $(SETUP_STAMP) ## Run all tests (quiet mode)
	$(RUN) -m pytest -q

test-verbose: $(SETUP_STAMP) ## Run tests with verbose output
	$(RUN) -m pytest -v -s

# haddolib / haddoapp -- should we have this here as well?
# NAS_URL ?= http://192.168.178.137:8081

# --- Utilities ---

clean: ## Remove venv, cache, and tmp files
	rm -rf $(VENV_DIR) .pytest_cache tmp
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
	find . -name "*.egg-info" -type d -prune -exec rm -rf {} +

# Leaves out the targets whose prerequisites name the other terminal's guard.
help: ## Show this help message (only the targets for this terminal)
	@echo "You are in the $(if $(filter vm,$(SIDE)),VM terminal (Git Bash),Mac terminal)."
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | grep -v -E '^[a-zA-Z0-9_-]+:[^#]*$(if $(filter vm,$(SIDE)),mac-only,vm-only)' | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# --- Collaboration ---
patch: ## Apply all *.patch files in the repo root, then move them to tmp/applied-patches/
	@ls *.patch >/dev/null 2>&1 || { echo "No *.patch files in the repo root"; exit 1; }
	git apply --check *.patch
	git apply *.patch
	@mkdir -p tmp/applied-patches
	mv *.patch tmp/applied-patches/

commit-hash: mac-only ## Copy the current commit hash to the clipboard, for the start of a session
	@printf 'Commit hash: `%s`' "$$(git rev-parse --short HEAD)" | pbcopy
	@echo "Commit hash copied to clipboard"

# --- Project Documentation ---

showtree: mac-only ## Show project directory structure (needs `tree`; mac-side)
	@tree -I ".venv|.venv-win|__pycache__|tmp|*.egg-info|.git|*.jpg|*_rejected.*|bak|*-private" -L 3

gentree: mac-only ## Save tree to tmp/project_tree.txt (needs `tree`; mac-side)
	@mkdir -p tmp
	@tree -I ".venv|.venv-win|__pycache__|tmp|*.egg-info|.git|*.jpg|*_rejected.*|bak|*-private" > tmp/project_tree.txt
	@echo "Project tree saved to tmp/project_tree.txt"

filesdump: mac-only gentree ## Create context dump for LLMs
	@echo "--- Generating filesdump ---"
	$(RUN) tools/concat_files.py manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"

filesdump-detailed: mac-only gentree ## Create context dump for LLMs with per-file size details
	@echo "--- Generating filesdump ---"
	$(RUN) tools/concat_files.py --detailed --sort manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"
