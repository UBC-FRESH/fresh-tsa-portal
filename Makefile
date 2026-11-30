SHELL := /bin/bash
PYTHON ?= python
PORT ?= 8794

.PHONY: all catalog instances full thlb qa package serve serve-public check-deploy test verify provenance check-provenance clean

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

serve-public:
	HOST=0.0.0.0 PORT=8080 ./scripts/run_portal.sh

check-deploy:
	./scripts/check_deployment.sh $${BASE_URL:-http://127.0.0.1:8794}

test:
	$(PYTHON) -m pytest -q

verify:
	$(PYTHON) scripts/verify.py

provenance:
	$(PYTHON) scripts/audit_instance_provenance.py

check-provenance:
	$(PYTHON) scripts/audit_instance_provenance.py --check

clean:
	rm -rf instances/tsa-* instances/manifest.json
