SHELL := /bin/bash
PYTHON ?= python
PORT ?= 8794

.PHONY: all catalog instances full serve test verify clean

all: catalog instances

catalog:
	$(PYTHON) scripts/build_catalog.py

instances:
	$(PYTHON) scripts/build_all.py --target-cells 160

full:
	$(PYTHON) scripts/promote_full_instances.py

serve:
	./scripts/run_portal.sh

test:
	$(PYTHON) -m pytest -q

verify:
	$(PYTHON) scripts/verify.py

clean:
	rm -rf instances/tsa-* instances/manifest.json
