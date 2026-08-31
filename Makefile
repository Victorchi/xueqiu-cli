.PHONY: install install-cli install-skill uninstall dev help

SKILL_SRC  := $(CURDIR)/agent-skills
CLAUDE_DIR := $(HOME)/.claude/skills
CURSOR_DIR := $(HOME)/.cursor/skills
CODEX_DIR  := $(HOME)/.codex/skills

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

install: install-cli install-skill ## Install CLI + AI Skills (recommended)

install-cli: ## Install xueqiu-cli globally via uv
	uv tool install --force .
	@echo "\n✅ xueqiu-cli installed: xueqiu=$$(which xueqiu)"

install-skill: ## Install AI Agent Skills (Cursor / Claude / Codex)
	@mkdir -p $(CLAUDE_DIR) $(CURSOR_DIR) $(CODEX_DIR)
	@for skill in $(SKILL_SRC)/*/; do \
		name=$$(basename $$skill); \
		rm -rf $(CLAUDE_DIR)/$$name $(CURSOR_DIR)/$$name $(CODEX_DIR)/$$name; \
		ln -sf $$skill $(CLAUDE_DIR)/$$name; \
		ln -sf $$skill $(CURSOR_DIR)/$$name; \
		ln -sf $$skill $(CODEX_DIR)/$$name; \
		echo "✅ skill [$$name] → ~/.claude/skills/ & ~/.cursor/skills/ & ~/.codex/skills/"; \
	done
	@echo "\nRestart Cursor / Claude Code / Codex for agents to discover xueqiu-cli."

uninstall: ## Uninstall CLI + Skills
	-uv tool uninstall xueqiu-cli 2>/dev/null
	@for skill in $(SKILL_SRC)/*/; do \
		name=$$(basename $$skill); \
		rm -f $(CLAUDE_DIR)/$$name $(CURSOR_DIR)/$$name $(CODEX_DIR)/$$name; \
		echo "🗑  removed skill [$$name]"; \
	done
	@echo "\n✅ Uninstall complete."

dev: ## Development mode (editable install + skill symlinks)
	uv sync 2>/dev/null || pip install -e .
	@$(MAKE) install-skill
	@echo "\nDev mode ready: xueqiu --help"

build: ## Build wheel for distribution
	uv build 2>/dev/null || python -m build
	@echo "\n✅ Built: $$(ls dist/*.whl 2>/dev/null | tail -1)"