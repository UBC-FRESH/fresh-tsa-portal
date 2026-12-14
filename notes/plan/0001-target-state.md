# Target-state plan

Date: 2026-12-14
Status: proposed
Scope: from the repository as it stands to a portal that can simulate a harvest-level directive for all 37 BC timber supply areas.

## 1. What the portal is for

An open, BC-scale fibre supply modelling portal. For every TSA it should carry a WS4 strategic model instance and an FHOPS operational plan that:

- reproduce the base case of the government timber supply review, including its allowable annual cut;
- reproduce how industrial licensees actually harvest, at operational resolution;
- estimate the cost and revenue cash flows that a harvest level induces;
- and therefore let anyone simulate a change in harvest level, such as the directive to move from harvesting about 50 percent of the AAC to 75 percent.

Everything is published: the datasets, the instances, the plans, the cash flows and their provenance. Nothing is scored by an invented gate; results are reported as the data gives them.

## 2. Where the project is

### 2.1 What exists

- **37 instances** in `tsa-instances-consistent`, every one carrying a WS4 run and an FHOPS block.
- **TSR source documents for all 37 TSAs** in `data/tsr_reference/`, with extracted text; `data/tsr/base_case_candidates/` holds the rationale sentences that state the base-case harvest projection for 34 TSAs.
- **A working WS4 toolchain**: `ws4 build`, `ws4 validate`, `ws4 simulate`; the compiler turns a recipe and a fragment inventory into a canonical dataset with accounts, features, products and strata.
- **The BatchTIPSY lane** in `fresh-tipsy`, used by five instances.
- **FHOPS** as a solver: a Pyomo model with HiGHS, a data contract for blocks, machines, landings and calendars, and a CLI.
- **Constraint registers for all 37 TSAs**, with 304 deferred spatial constraints across 214 required layers, and an acquisition tool that has already fetched three layers for TSA 01.
- **An economics prototype** for TSA 27: log-gate prices, recovery coefficients, facility specifications and a mill willingness-to-pay table.
- **A scenario mechanism**: the stock-NDY rollout already builds targets from a profile and runs all 37 instances.

### 2.2 What is wrong or missing

| Area | Evidence | Consequence |
| --- | --- | --- |
| Four compilation lineages | 28 instances on `compiled-tsr`, 5 on `compiled-btc`, 3 on `compiled-reconstructed`, 1 on `compiled-35au-gw` | A scenario written for one instance does not apply to all |
| Five run kinds | 28 `base_case_tsr`, 5 `base_case_btc`, 2 `reconstructed_harvest`, 1 `base_case_tsr_35au_gw`, 1 `base_case_evenflow_young` | Results are not comparable across TSAs |
| The base case is not the TSR base case everywhere | harvest target ranges from 0.81 to 1.97 times the AAC; the QA report flags 6 instances (tsa-12, 25, 31 harvest above 150 percent of the horizon AAC; tsa-29 variability above 25 percent; tsa-46, 47 managed volume above 1500 m3/ha) | BAU AAC reproduction is unproven |
| The TSR profile is not parsed | `data/bc_scale_status.md` marks many packages `text_extracted_needs_table_parser`; the base-case projection exists only as candidate sentences | The reference profile is not machine-readable |
| The operational layer is a stub | all 37 instances carry the same FHOPS block: 8 blocks, 120,000 m3, 130 days, described as a pilot | No licensee harvesting behaviour at TSA scale |
| Economics is a one-TSA prototype | mill economics exists for TSA 27 only | No cash flows for BAU or alternative scenarios |
| Missing instance metrics | `max_sustainable_m3_per_year` is absent for 33 of 37 instances | The headroom that a directive needs is unknown for most TSAs |
| The catalog is stale | `data/catalog/tsa_catalog.csv` still describes validated instances as screening | The portal misreports its own state |
| The published release is defective | `bc-scale-v1.6` on `main` pins a dataset whose content differs from the run for 29 of 35 instances and carries stock metrics from the withdrawn `bc-scale-v1.1` | The published artefact does not say what the data says |

## 3. Target state, stated so it can fail

- **T1 Consistent datasets.** All 37 WS4 datasets are compiled by one recipe schema, with one track naming convention and one feature and account vocabulary. Curve provenance (BatchTIPSY, TSR tables, reconstruction) is declared per instance, not expressed as a different compilation path. A validator fails on vocabulary drift.
- **T2 TSR base-case reproduction.** For each TSA the parsed TSR base-case harvest profile is the instance's target profile; the model meets it in every period; the land base matches the TSR's AFLB and THLB within a stated tolerance; the QA report carries no unexplained flag.
- **T3 Operational plans.** Each TSA has an FHOPS plan built from its own strategic schedule: candidate blocks, machines and crews, landings, calendar, road network and mills, solved and validated, with delivered volume by mill and period.
- **T4 Cash flows.** Each TSA has a cash-flow model: harvesting, hauling and road costs, stumpage, and mill-gate revenue by product, discounted, per period, with every unit cost carrying a source.
- **T5 The directive.** For all 37 TSAs the portal publishes three runs: the TSR base case, a harvest level of 50 percent of AAC, and a harvest level of 75 percent of AAC, each with fibre supply by species and product, operational feasibility, and cash flows.
- **T6 Publication.** Datasets, instances, plans, cash flows and their provenance are published; the gates are green; nothing is scored by an invented gate.

## 4. The path

Phase 6 is this plan. The work it describes is phases 7 to 13.

### P7 Cleanup and release repair

Goal: the repository says what it is.

Tasks:

- Merge the queued pull requests in order (#12, then #13).
- Re-point or replace the `bc-scale-v1.6` tag and the GitHub Release so they carry the corrected bundle, and correct the release notes.
- Regenerate `data/catalog/tsa_catalog.csv` from the instances so the portal stops calling validated instances screening.
- Record the stale femic branch and the `tsa-instances-consistent` repository's missing planning surfaces as decisions, not silent state.

Acceptance: `main`'s roadmap matches the repository; the release verifies with the dataset pins checked; the catalog agrees with the instances.

Depends on: nothing. This is the only phase that can start today.

### P8 One compilation lineage

Goal: T1.

Tasks:

- Define the single recipe schema: state variables, track naming, feature and account vocabulary, curve provenance fields.
- Bring the four lineages onto it. The BTC and TSR curve sources stay; the reconstructed and 35au-gw special cases become declared provenance, not separate paths.
- Add a dataset validator that fails on vocabulary drift, missing provenance, or a dataset whose tables do not match its manifest.

Acceptance: all 37 datasets pass the same validator; a scenario expressed once runs on all 37.

Depends on: P7.

Stop condition: an instance cannot be expressed in the common schema without losing a documented TSR rule. That instance is carried as an exception with its reason in the register.

### P9 TSR base-case reproduction

Goal: T2.

Tasks:

- Parse the base-case harvest projection and the land base from each TSR data package and rationale. The candidate sentences already identify the projection; the tables still need a parser.
- Rebuild each instance's `base_case_profile.csv` from the parsed TSR profile.
- Re-run each instance and compare: profile met in every period, land base within tolerance, no unexplained QA flag.
- Record, per TSA, the TSR profile, the model result and the difference.

Acceptance: a 37-row table of parsed TSR profile against model result, with every difference explained or fixed; the QA report's flagged count falls to zero or to documented exceptions.

Depends on: P8.

Stop condition: a data package is not obtainable or its tables cannot be parsed. The TSA is then reported as unverified, not as reproduced.

### P10 Operational layer at TSA scale

Goal: T3.

Tasks:

- Build the FHOPS scenario from the strategic schedule: candidate blocks in schedule order, with their volumes and species.
- Parameterise machines, crews, landings and calendars per TSA, with sources for each parameter.
- Attach the road network and the mill set; solve; validate; report delivered volume by mill and period.
- Replace the 8-block pilot in all 37 instances.

Acceptance: each TSA has a solved plan whose delivered volume matches its strategic schedule within a stated tolerance, and whose parameters carry sources.

Depends on: P8 and P9, and the road and facility data in section 5.

Stop condition: solve time or data availability makes a TSA-scale plan infeasible for a TSA. That TSA is reported with the reason.

### P11 Cost and revenue cash flows

Goal: T4.

Tasks:

- Generalise the TSA 27 prototype: harvesting and hauling cost from the operational plan, road construction and maintenance, stumpage, and mill-gate revenue by product from the price table and recovery coefficients.
- Discount per period; report per TSA and per scenario.
- A validator that fails when a unit cost has no source.

Acceptance: a cash-flow table per TSA with sourced unit costs, and a validator that fails on an unsourced cost.

Depends on: P10, and the price and stumpage data in section 5.

### P12 The harvest-level directive

Goal: T5.

Tasks:

- Add a harvest-level axis to the scenario mechanism: the same land base and constraints, with the profile set to 50 percent and 75 percent of the AAC. The existing NDY rollout shows the machinery.
- Run strategic, operational and cash-flow layers for each level.
- Report, per TSA: fibre supply by species and product, whether the level is operationally deliverable, the cash flows, and which constraints bind.
- State plainly that the 50 percent level is an assumption unless actual harvest by TSA is acquired.

Acceptance: three runs for each of the 37 TSAs, published with their inputs, and a summary that names the TSAs where the directive is not deliverable and why.

Depends on: P9, P10, P11.

### P13 Publication

Goal: T6.

Tasks:

- Publish datasets, instances, plans and cash flows with provenance.
- Document the model contract, the scenario definitions and the limits.
- Keep the gates green.

Acceptance: a reader can reproduce a published scenario from the published inputs.

## 5. Data the plan depends on

| Data | State | Needed for | Fallback |
| --- | --- | --- | --- |
| TSR data packages and rationales | present for 37 TSAs, text extracted | P9 | none needed |
| TSR base-case tables | not parsed | P9 | report the TSA as unverified |
| Constraint payloads | three layers acquired for TSA 01; 304 constraints deferred | P9, P12 | keep the constraint deferred and say so |
| Actual harvest by TSA | not present | P12 | state the 50 percent level as an assumption |
| Mill and facility data | present, prototype scope | P10, P11 | parameterise with a stated source |
| Product prices and recovery coefficients | present for the TSA 27 prototype | P11 | report the cash flow as partial |
| Stumpage rates | not present | P11 | report revenue before stumpage, and say so |
| Road networks | present for some TSAs | P10 | use straight-line haul distance and say so |
| Crew and machine parameters | not present | P10 | parameterise with a stated source |

## 6. Risks and stop conditions

- **Access-only sources.** The FAIB THLB is access-only, which is why the portal reconstructs a land base. Any step that needs that layer must stay a reconstruction with a stated method.
- **The TSR table parser.** P9 depends on parsing tables that are currently text. If a package cannot be parsed, the TSA is reported unverified.
- **Solve time.** FHOPS at TSA scale may not solve for the largest TSAs within a practical budget. Those TSAs are reported with a heuristic result and the reason.
- **Constraint coverage.** Only the constraints with a payload and a representable form can be applied; the rest stay deferred and visible.
- **Effort.** This is a multi-phase programme. P7 is days; P8 and P9 are the long poles; P10 to P12 depend on data that may need acquisition.

## 7. How the plan is verified

Every phase leaves the dashboard green and adds a validator that can fail:

- P7: the release verifier with dataset pins checked; the catalog agrees with the instances.
- P8: a dataset validator over all 37 datasets.
- P9: a per-TSA comparison of the parsed TSR profile against the model result.
- P10: an operational plan whose delivered volume matches the strategic schedule.
- P11: a cash-flow validator that fails on an unsourced unit cost.
- P12: three published runs per TSA with their inputs.
- P13: a reproduction check from published inputs.
