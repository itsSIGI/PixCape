PYTHON ?= python3

.PHONY: all sprites packages workbench macos-app tauri-build clean

all: sprites packages workbench macos-app

sprites:
	$(PYTHON) scripts/generate_cursor_pack.py

packages:
	$(PYTHON) scripts/build_os_packages.py

workbench:
	$(PYTHON) scripts/build_workbench.py

macos-app:
	./scripts/build_macos_app.sh

tauri-build:
	cd src-tauri && cargo tauri build

clean:
	rm -rf dist ui-dist PixCape.app AgentPointers.app cursor_pack_data.js
