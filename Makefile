SHELL := /bin/bash
PYTHON ?= python
PORT ?= 8794
RELEASE ?= bc-scale-v1.6
JOBS ?= 6
RELEASE_FLAGS ?= --skip-simulate
NDY_SECONDS ?= 600

.PHONY: all catalog instances full thlb qa package serve serve-public check-deploy test verify provenance check-provenance release release-check ci clean ndy-rollout ndy-publish ndy-check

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

release:
	$(PYTHON) scripts/build_bc_scale_release.py --version $(RELEASE) $(RELEASE_FLAGS)

release-check:
	$(PYTHON) scripts/verify_bc_scale_release.py --release releases/$(RELEASE)

ndy-rollout:
	$(PYTHON) scripts/rollout_ndy_stock.py --all --skip --jobs $(JOBS) --iterations 1000000 --state-max-seconds $(NDY_SECONDS)

ndy-publish:
	$(PYTHON) scripts/publish_ndy_stock.py

ndy-check:
	$(PYTHON) scripts/check_ndy_rollout.py

ci: test check-provenance release-check

clean:
	rm -rf instances/tsa-* instances/manifest.json
