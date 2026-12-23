# Override the port if auto-detect picks the wrong device:
#   make deploy PORT=/dev/ttyACM0
PORT ?= auto
MPREMOTE := mpremote connect $(PORT)
TILEGEN := uvx --from git+https://github.com/bengosney/tileset.git tileset
PIXELORAMA ?= flatpak run --filesystem=$(CURDIR) com.orama_interactive.Pixelorama

SRC := $(wildcard src/*.py)
PACKAGES := $(filter-out __pycache__,$(notdir $(patsubst %/,%,$(wildcard src/*/))))
PACKAGE_SRC := $(foreach package,$(PACKAGES),$(wildcard src/$(package)/*.py))
ASSETS := $(sort $(wildcard assets/*) assets/tileset.16bpp)
PROPS_PXO := $(wildcard raw_assets/props/*.pxo)
BUSH_SIZES := 8x16 16x16 32x16
BUSHES := $(foreach size,$(BUSH_SIZES),raw_assets/props/bush_$(size).png)
PROPS := $(sort $(wildcard raw_assets/props/*.png) $(PROPS_PXO:.pxo=.png) $(PROPS_PXO:.pxo=.json) $(BUSHES))
DEPLOY_LOG := deploy.log

.PHONY: deploy redeploy run ls repl reset help assets builtins

## Copy files changed since the last deploy to the PicoSystem
deploy: $(DEPLOY_LOG)

## Copy the whole project, for a new or wiped PicoSystem
redeploy:
	rm -f $(DEPLOY_LOG)
	$(MAKE) deploy

# The log's modified time is how make knows which files have changed
# fs cp flattens paths, so each package under src/ is copied into its own folder,
# all in one connection
$(DEPLOY_LOG): $(SRC) $(PACKAGE_SRC) $(ASSETS)
	$(MPREMOTE) exec "import os; [os.mkdir(d) for d in ($(foreach package,$(PACKAGES),'$(package)',)) if d not in os.listdir()]" \
		$(if $(filter-out $(PACKAGE_SRC),$?),+ fs cp $(filter-out $(PACKAGE_SRC),$?) :) \
		$(foreach package,$(PACKAGES),$(if $(filter src/$(package)/%,$?),+ fs cp $(filter src/$(package)/%,$?) :$(package)/))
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
assets: assets/tileset.16bpp assets/adventurer.16bpp assets/props.16bpp


assets/adventurer.16bpp src/sprites/adventurer.py &: tools/character.py $(wildcard raw_assets/adventurer/*.png)
	uv run tools/character.py raw_assets/adventurer

assets/props.16bpp src/sprites/props.py &: tools/props.py tools/character.py $(PROPS)
	uv run tools/props.py raw_assets/props

# bush_<width>x<height>.png, from BUSH_SIZES
raw_assets/props/bush_%.png: tools/bushes.py
	uv run tools/bushes.py $(subst x, ,$*) $@

raw_assets/%.png raw_assets/%.json: raw_assets/%.pxo
	$(PIXELORAMA) --headless --quit -- --export --spritesheet --json -o $(CURDIR)/raw_assets/$*.png $(CURDIR)/$<

tileset/tileset.16bpp: tileset.toml
	$(TILEGEN) generate

assets/%: tileset/%
	@mkdir -p $(@D)
	cp $< $@

clean:
	rm -rf tileset
