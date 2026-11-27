SHELL := /bin/bash
PYTHON ?= python
PORT ?= 8794

.PHONY: all catalog instances full thlb qa package serve test verify clean

all: catalog instances

catalog:
	$(PYTHON) scripts/build_catalog.py

instances:
	$(PYTHON) scripts/build_all.py --target-cells 160

full:
	$(PYTHON) scripts/promote_full_instances.py

thlb:
	$(PYTHON) scripts/promote_thlb_optimized_batch.py --jobs 4

qa:
	$(PYTHON) scripts/qa_report.py

package:
	$(PYTHON) scripts/package_instances.py

serve:
	./scripts/run_portal.sh

test:
	$(PYTHON) -m pytest -q

verify:
	$(PYTHON) scripts/verify.py

clean:
	rm -rf instances/tsa-* instances/manifest.json
