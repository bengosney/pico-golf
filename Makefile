# Override the port if auto-detect picks the wrong device:
#   make deploy PORT=/dev/ttyACM0
PORT ?= auto
MPREMOTE := mpremote connect $(PORT)
TILEGEN := uvx --from git+https://github.com/bengosney/tileset.git tileset
PIXELORAMA ?= flatpak run --filesystem=$(CURDIR) com.orama_interactive.Pixelorama

SRC := $(wildcard src/*.py)
SPRITES := $(wildcard src/sprites/*.py)
ASSETS := $(sort $(wildcard assets/*) assets/tileset.16bpp)
EQUIPMENT_PXO := $(wildcard raw_assets/equipment/*.pxo)
EQUIPMENT := $(sort $(wildcard raw_assets/equipment/*.png) $(EQUIPMENT_PXO:.pxo=.png) $(EQUIPMENT_PXO:.pxo=.json))
DEPLOY_LOG := deploy.log

.PHONY: deploy redeploy run ls repl reset help assets builtins

## Copy files changed since the last deploy to the PicoSystem
deploy: $(DEPLOY_LOG)

## Copy the whole project, for a new or wiped PicoSystem
redeploy:
	rm -f $(DEPLOY_LOG)
	$(MAKE) deploy

# The log's modified time is how make knows which files have changed
# fs cp flattens paths, so the sprites package is copied into its own folder
$(DEPLOY_LOG): $(SRC) $(SPRITES) $(ASSETS)
	$(if $(filter-out $(SPRITES),$?),$(MPREMOTE) fs cp $(filter-out $(SPRITES),$?) :)
	$(if $(filter $(SPRITES),$?),$(MPREMOTE) exec "import os; 'sprites' in os.listdir() or os.mkdir('sprites')" + fs cp $(filter $(SPRITES),$?) :sprites/)
	@for file in $?; do echo "$$(date '+%F %T') $$file" >> $@; done

## Deploy changed files and run main.py
run: deploy
	$(MPREMOTE) run src/main.py

## List files on the PicoSystem
ls:
	$(MPREMOTE) fs ls

## Open a REPL on the PicoSystem
repl:
	$(MPREMOTE) repl

## Reboot the PicoSystem
reset:
	$(MPREMOTE) reset

## Show this help
help:
	@awk '/^## / { desc = substr($$0, 4); next } /^[a-z-]+:/ && desc { sub(/:.*/, ""); printf "%-8s %s\n", $$0, desc } { desc = "" }' $(MAKEFILE_LIST)

## Copy the PicoSystem globals in __builtins__.pyi into ruff's config
builtins:
	python3 tools/ruff_builtins.py

## Rebuild the sprite sheets and their modules
assets: assets/tileset.16bpp assets/adventurer.16bpp assets/equipment.16bpp


assets/adventurer.16bpp src/sprites/adventurer.py &: tools/character.py $(wildcard raw_assets/adventurer/*.png)
	uv run tools/character.py raw_assets/adventurer

assets/equipment.16bpp src/sprites/equipment.py &: tools/equipment.py tools/character.py $(EQUIPMENT)
	uv run tools/equipment.py raw_assets/equipment

raw_assets/%.png raw_assets/%.json: raw_assets/%.pxo
	$(PIXELORAMA) --headless --quit -- --export --spritesheet --json -o $(CURDIR)/raw_assets/$*.png $(CURDIR)/$<

tileset/tileset.16bpp: tileset.toml
	$(TILEGEN) generate

assets/%: tileset/%
	@mkdir -p $(@D)
	cp $< $@

clean:
	rm -rf tileset
