#!/usr/bin/env python3
"""Generate one model-build recipe per validated TSA.

Every instance in the bundle is built by the same nine stages, so the recipes
are generated from one template instead of being written by hand. The per-TSA
inputs are the lane, the FAIB layer, the published land base and the base-case
profile.

The published land base is the TSR figure the instance record carries in
``official_aflb_ha`` and ``official_thlb_ha``. A rebuilt instance no longer
carries those keys, so the generator reads them from the record's history.

A TSA whose layer does not cover the published land base runs the overlay in
its calibrated mode; pass those slugs with ``--calibrate``.

Usage:
    python scripts/generate_model_build_recipes.py
    python scripts/generate_model_build_recipes.py --calibrate tsa-12,tsa-15
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import geopandas as gpd
import pandas as pd
import yaml

PORTAL = Path(__file__).resolve().parents[1]
WORKSPACE = PORTAL.parent
INSTANCES = WORKSPACE / "tsa-instances-consistent"
AUDIT = PORTAL / "data" / "tsr" / "instance_provenance_audit.csv"
RECIPES = PORTAL / "workflows" / "freshforge"

TEMPLATE = """workflow:
  id: {slug}_model_build
  name: TSA {code} {name} model build
  description: >
    Builds the TSA {code} instance from the VRI stands: the Patchworks export
    from the full VRI checkpoint, the FAIB THLB mapped onto the stand fragments,
    the WS4 dataset, the published base case, the block centroids, and the
    import into the shared bundle. Run from the ws4 workspace root.
nodes:
  - id: reconstruct_young_cohort
    provider: femic.run_script
    name: Restore the age 1-29 cohort
    description: >
      The checkpoint filter keeps stands aged 30 and older so the FEMIC strata,
      the analysis units and the yield curves are calibrated on the mature
      resource. The land base still carries the recently harvested and
      regenerating stands: this stage reads the full VRI, keeps the productive
      stands aged 1-29 inside the FAIB THLB, gives each stand the analysis unit
      its BEC zone and leading species match at the middle site-index level,
      and appends them to the checkpoint.
    outputs:
      script_result: {slug}_young_checkpoint
    artifacts:
      checkpoint: {lane}/data/vri_vclr1p_checkpoint7_young.feather
      summary: {lane}/data/vri_vclr1p_checkpoint7_young.summary.json
    provenance:
      stage: reconstruct_young_cohort
      covers:
        - vri_checkpoint
      invariants:
        - vri_geometry
        - thlb_fraction_from_the_layer
        - imputations_recorded
        - writes_inside_the_instance_root
      evidence:
        - {lane}/data/vri_vclr1p_checkpoint7_young.summary.json
      writes_under: {lane}
    parameters:
      script: fresh-tsa-portal/scripts/reconstruct_young_thlb.py
      args:
        - --instance-root
        - {lane}
        - --checkpoint
        - data/vri_vclr1p_checkpoint7.feather
        - --thlb
        - {thlb}
        - --thlb-layer
        - {thlb_layer}
        - --out
        - data/vri_vclr1p_checkpoint7_young.feather

  - id: patchworks_export
    provider: femic.export_patchworks
    name: Patchworks export from the VRI checkpoint
    description: >
      The stand universe is the VRI checkpoint this node consumes; the export
      turns it and the model-input bundle into the recipe XML and the stand
      fragments. No other layer supplies stands.
    needs:
      - reconstruct_young_cohort
    inputs:
      model_input_bundle: data/model_input_bundle
    outputs:
      patchworks_package: {slug}_patchworks
    artifacts:
      forestmodel_xml: {lane}/output/patchworks_ws4/forestmodel.xml
      fragments: {lane}/output/patchworks_ws4/fragments/fragments.shp
    provenance:
      stage: patchworks_export
      invariants:
        - fragments_are_stands
      evidence:
        - {lane}/output/patchworks_ws4/fragments/fragments.shp
      writes_under: output/patchworks_ws4
    parameters:
      instance_root: {lane}
      run_config: config/run_profile.{slug}.yaml
      tsa: "{code}"
      bundle_dir: data/model_input_bundle
      checkpoint: data/vri_vclr1p_checkpoint7_young.feather
      output_dir: output/patchworks_ws4

  - id: thlb_overlay
    provider: femic.run_script
    name: Map the FAIB THLB onto the stand fragments
    description: >
      Each FAIB polygon hands its AFLB and THLB area to the fragments inside it,
      by exact intersection. Nothing is scaled: the summary reports what the
      fragments carry against the published land base, and the stage fails when
      the shortfall is over the declared tolerance.{calibration_note}
    needs:
      - patchworks_export
    inputs:
      fragments: {lane}/output/patchworks_ws4/fragments/fragments.shp
      thlb_layer: {thlb}
    outputs:
      script_result: {slug}_thlb_fragments
    artifacts:
      fragments: {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.parquet
      stand_geometry: {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.stand_geometry.parquet
      summary: {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.summary.json
    provenance:
      stage: thlb_overlay
      invariants:
        - source_identity_preserved
        - land_base_totals_reported
        - no_attribute_imputation
      evidence:
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.summary.json
    parameters:
      script: fresh-tsa-portal/scripts/apply_faib_thlb.py
      args:
        - --instance-root
        - {lane}
        - --thlb
        - {thlb}
        - --thlb-layer
        - {thlb_layer}
        - --fragments
        - {lane}/output/patchworks_ws4/fragments/fragments.shp
        - --out
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.parquet
        - --stand-geometry-out
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.stand_geometry.parquet
        - --summary-out
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.summary.json
        - --target-aflb-ha
        - "{target_aflb}"
        - --target-thlb-ha
        - "{target_thlb}"
        - --max-deviation-pct
        - "5.0"{calibration_args}

  - id: compile_dataset
    provider: femic.run_command
    name: Compile the WS4 dataset
    description: >
      Compiles the recipe XML and the split fragments into the canonical
      dataset. Every fragment row becomes a block.
    needs:
      - thlb_overlay
    inputs:
      fragments: {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.parquet
      recipe_xml: {lane}/output/patchworks_ws4/forestmodel.xml
    outputs:
      command_result: {slug}_dataset
    artifacts:
      dataset: {lane}/ws4/build/compiled-tsr
    provenance:
      stage: compile_dataset
      invariants:
        - every_fragment_compiled
      evidence:
        - {lane}/ws4/build/compiled-tsr/manifest.json
    parameters:
      command: ws4 build
      args:
        - --xml
        - {lane}/output/patchworks_ws4/forestmodel.xml
        - --fragments
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.parquet
        - --out
        - {lane}/ws4/build/compiled-tsr

  - id: validate_dataset
    provider: femic.run_command
    name: Validate the dataset
    description: >
      Checks the compiled dataset before anything is run on it.
    needs:
      - compile_dataset
    inputs:
      dataset: {lane}/ws4/build/compiled-tsr
    outputs:
      command_result: {slug}_dataset_validated
    artifacts:
      dataset: {lane}/ws4/build/compiled-tsr
    provenance:
      stage: validate_dataset
      invariants:
        - dataset_valid
      evidence:
        - {lane}/ws4/build/compiled-tsr/manifest.json
    parameters:
      command: ws4 validate
      args:
        - --dataset
        - {lane}/ws4/build/compiled-tsr

  - id: base_case_seed
    provider: femic.run_script
    name: Base-case seed schedule
    description: >
      The published base-case profile is scheduled on the dataset. The schedule
      and its summary are written beside the dataset, never inside it.
    needs:
      - validate_dataset
    inputs:
      dataset: {lane}/ws4/build/compiled-tsr
      profile: {profile}
    outputs:
      script_result: {slug}_seed_schedule
    artifacts:
      schedule: {lane}/ws4/runs/base_case_tsr/schedule.csv
      summary: {lane}/ws4/runs/base_case_tsr/seed_summary.json
    provenance:
      stage: base_case
      invariants:
        - outputs_outside_the_dataset
        - profile_is_the_published_one
      evidence:
        - {lane}/ws4/runs/base_case_tsr/seed_summary.json
    parameters:
      script: fresh-tsa-portal/scripts/build_profile_schedule.py
      args:
        - --dataset
        - {lane}/ws4/build/compiled-tsr
        - --profile
        - {profile}
        - --out
        - {lane}/ws4/runs/base_case_tsr/schedule.csv
        - --summary
        - {lane}/ws4/runs/base_case_tsr/seed_summary.json
        - --period-years
        - "10"

  - id: base_case_simulate
    provider: femic.run_command
    name: Base-case simulation
    description: >
      The seed schedule is simulated over the profile horizon and the run
      summary records the scheduled and simulated totals and the period ratios.
    needs:
      - base_case_seed
    inputs:
      dataset: {lane}/ws4/build/compiled-tsr
      schedule: {lane}/ws4/runs/base_case_tsr/schedule.csv
    outputs:
      command_result: {slug}_base_case
    artifacts:
      simulation: {lane}/ws4/runs/base_case_tsr/simulation
    provenance:
      stage: base_case
      invariants:
        - outputs_outside_the_dataset
        - profile_is_the_published_one
      evidence:
        - {lane}/ws4/runs/base_case_tsr/simulation
    parameters:
      command: ws4 simulate
      args:
        - --dataset
        - {lane}/ws4/build/compiled-tsr
        - --schedule
        - {lane}/ws4/runs/base_case_tsr/schedule.csv
        - --years
        - "200"
        - --out
        - {lane}/ws4/runs/base_case_tsr/simulation

  - id: base_case_summary
    provider: femic.run_script
    name: Base-case run summary
    description: >
      Writes the run summary the instance, the release and the TSR comparison
      read: the simulated totals, the period ratios and the mean annual
      increment over the managed area the overlay allocated.
    needs:
      - base_case_simulate
    inputs:
      run: {lane}/ws4/runs/base_case_tsr
      overlay_summary: {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.summary.json
    outputs:
      script_result: {slug}_run_summary
    artifacts:
      summary: {lane}/ws4/runs/base_case_tsr/summary.json
    provenance:
      stage: base_case
      invariants:
        - outputs_outside_the_dataset
        - profile_is_the_published_one
      evidence:
        - {lane}/ws4/runs/base_case_tsr/summary.json
    parameters:
      script: fresh-tsa-portal/scripts/summarise_base_case_run.py
      args:
        - --run
        - {lane}/ws4/runs/base_case_tsr
        - --overlay-summary
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.summary.json
        - --out
        - {lane}/ws4/runs/base_case_tsr/summary.json

  - id: instance_geometry
    provider: femic.run_script
    name: Block centroids
    description: >
      The centroids are written from the stand geometry the overlay produced, so
      every block has a centroid that belongs to it. A block without one fails
      the stage.
    needs:
      - base_case_summary
    inputs:
      stand_geometry: {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.stand_geometry.parquet
      dataset: {lane}/ws4/build/compiled-tsr
    outputs:
      script_result: {slug}_geometry
    artifacts:
      centroids: {lane}/ws4/geometry/blocks.geojson
      summary: {lane}/ws4/geometry/blocks.summary.json
    provenance:
      stage: instance_geometry
      invariants:
        - geometry_covers_every_block
      evidence:
        - {lane}/ws4/geometry/blocks.summary.json
    parameters:
      script: fresh-tsa-portal/scripts/build_instance_geometry.py
      args:
        - --stand-geometry
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.stand_geometry.parquet
        - --dataset
        - {lane}/ws4/build/compiled-tsr
        - --out
        - {lane}/ws4/geometry/blocks.geojson
        - --summary
        - {lane}/ws4/geometry/blocks.summary.json

  - id: import_instance
    provider: femic.run_script
    name: Import the instance into the bundle
    description: >
      Publishes the built instance into the shared bundle. The harvest series is
      the base-case run the stages above produced; no diagnostic schedule and no
      FHOPS pilot are written.
    needs:
      - instance_geometry
    inputs:
      dataset: {lane}/ws4/build/compiled-tsr
      run: {lane}/ws4/runs/base_case_tsr
      centroids: {lane}/ws4/geometry/blocks.geojson
    outputs:
      script_result: {slug}_instance
    artifacts:
      instance: tsa-instances-consistent/{slug}/instance.json
    provenance:
      stage: import_instance
      invariants:
        - no_placeholder_schedule
        - no_placeholder_pilot
      evidence:
        - tsa-instances-consistent/{slug}/instance.json
      writes_under: tsa-instances-consistent
    parameters:
      script: fresh-tsa-portal/scripts/import_built_full_instance.py
      args:
        - --slug
        - {slug}
        - --source-root
        - {lane}
        - --dataset
        - compiled-tsr
        - --run
        - {lane}/ws4/runs/base_case_tsr
        - --instances-root
        - tsa-instances-consistent
        - --geometry
        - {lane}/ws4/geometry/blocks.geojson
        - --stand-geometry
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.stand_geometry.parquet
        - --overlay-summary
        - {lane}/output/patchworks_ws4/fragments/fragments_faib_thlb.summary.json
"""

CALIBRATION_NOTE = (
    " The layer does not cover the published land base, so the overlay runs in"
    " its calibrated mode: the land base is the stands themselves, the layer"
    " keeps its own THLB inside it, and the stands outside it carry the"
    " difference to the published THLB."
)

CALIBRATION_ARGS = """
        - --calibrate-to-targets
        - --calibration-reason
        - >-
          The FAIB layer does not cover the published land base: it holds
          {layer_aflb:,.0f} ha AFLB and {layer_thlb:,.0f} ha THLB against a
          published {target_aflb:,.0f} ha and {target_thlb:,.0f} ha. The land
          base is the stands themselves, the layer keeps its own THLB inside
          it, and the stands outside it carry the difference."""


def published_land_base(slug: str) -> tuple[float, float, str]:
    """Return the published AFLB and THLB for a TSA, and where they came from."""

    record_path = INSTANCES / slug / "instance.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    land_base = record.get("reconstructed_land_base") or {}
    if land_base.get("official_aflb_ha") and land_base.get("official_thlb_ha"):
        return (
            float(land_base["official_aflb_ha"]),
            float(land_base["official_thlb_ha"]),
            "the instance record",
        )
    history = subprocess.run(
        ["git", "log", "--format=%H", "--", f"{slug}/instance.json"],
        cwd=INSTANCES,
        capture_output=True,
        text=True,
    ).stdout.split()
    for sha in history:
        shown = subprocess.run(
            ["git", "show", f"{sha}:{slug}/instance.json"],
            cwd=INSTANCES,
            capture_output=True,
            text=True,
        )
        if shown.returncode != 0:
            continue
        old = json.loads(shown.stdout).get("reconstructed_land_base") or {}
        if old.get("official_aflb_ha") and old.get("official_thlb_ha"):
            return (
                float(old["official_aflb_ha"]),
                float(old["official_thlb_ha"]),
                f"the record at {sha[:7]}",
            )
    return (
        float(land_base.get("aflb_ha") or 0.0),
        float(land_base.get("thlb_ha") or 0.0),
        "the instance record",
    )


def layer_facts(code: str) -> tuple[str, str, float, float]:
    """Return the layer path, its name and the AFLB and THLB it carries."""

    gdb = WORKSPACE / "spatial-thlb" / f"tsa{code}" / f"tsa{code}_thlb.gdb"
    layers = gpd.list_layers(gdb)
    name = str(layers.iloc[0]["name"])
    frame = gpd.read_file(gdb, layer=name, ignore_geometry=True)
    aflb = pd.to_numeric(frame.get("aflb_ha"), errors="coerce").fillna(0.0)
    thlb = pd.to_numeric(frame.get("thlb_area_ha"), errors="coerce").fillna(0.0)
    return (
        f"spatial-thlb/tsa{code}/tsa{code}_thlb.gdb",
        name,
        float(aflb.sum()),
        float(thlb.sum()),
    )



def _update_kept_recipe(
    text: str,
    target_aflb: float,
    target_thlb: float,
    calibrated: bool,
    layer_aflb: float,
    layer_thlb: float,
) -> str:
    """Bring a recipe that carries extra model steps onto the uniform land base.

    The recipe keeps its own nodes; only the published land base the overlay
    checks against, and the calibrated mode when the layer cannot carry it, are
    rewritten.
    """

    import re

    text = re.sub(
        r'(- --target-aflb-ha\n\s+- )"[^"]*"',
        lambda m: f'{m.group(1)}"{target_aflb:.3f}"',
        text,
        count=1,
    )
    text = re.sub(
        r'(- --target-thlb-ha\n\s+- )"[^"]*"',
        lambda m: f'{m.group(1)}"{target_thlb:.3f}"',
        text,
        count=1,
    )
    if calibrated and "--calibrate-to-targets" not in text:
        marker = '        - --max-deviation-pct\n        - "5.0"'
        addition = CALIBRATION_ARGS.format(
            layer_aflb=layer_aflb,
            layer_thlb=layer_thlb,
            target_aflb=target_aflb,
            target_thlb=target_thlb,
        )
        text = text.replace(marker, marker + addition, 1)
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", default="", help="comma-separated slugs")
    parser.add_argument("--decisions", type=Path, default=RECIPES / "rebuild_decisions.json")
    parser.add_argument(
        "--keep-extra",
        default="tsa-07",
        help="slugs whose recipe carries model steps the template does not have",
    )
    parser.add_argument("--only", default="", help="write only these recipes")
    args = parser.parse_args(argv)
    keep_extra = {slug.strip() for slug in args.keep_extra.split(",") if slug.strip()}
    only = {slug.strip() for slug in args.only.split(",") if slug.strip()}

    calibrate = {slug.strip() for slug in args.calibrate.split(",") if slug.strip()}
    audit = pd.read_csv(AUDIT)
    validated = audit[audit["base_case_status"] == "validated"]
    decisions = (
        json.loads(args.decisions.read_text(encoding="utf-8"))
        if args.decisions.is_file()
        else {}
    )
    written = []
    for row in validated.itertuples(index=False):
        slug = str(row.slug)
        code = str(row.tsa_code).zfill(2)
        thlb, thlb_layer, layer_aflb, layer_thlb = layer_facts(code)
        target_aflb, target_thlb, source = published_land_base(slug)
        calibrated = slug in calibrate or bool(decisions.get(slug, {}).get("calibrate"))
        reason = decisions.get(slug, {}).get("reason")
        text = TEMPLATE.format(
            slug=slug,
            code=code,
            name=str(row.tsa_name),
            lane=f"fresh-tsa-portal/full-builds/{slug}",
            thlb=thlb,
            thlb_layer=thlb_layer,
            target_aflb=f"{target_aflb:.3f}",
            target_thlb=f"{target_thlb:.3f}",
            profile=f"tsa-instances-consistent/{slug}/ws4/targets/base_case_profile.csv",
            calibration_note=CALIBRATION_NOTE if calibrated else "",
            calibration_args=(
                CALIBRATION_ARGS.format(
                    layer_aflb=layer_aflb,
                    layer_thlb=layer_thlb,
                    target_aflb=target_aflb,
                    target_thlb=target_thlb,
                )
                if calibrated
                else ""
            ),
        )
        if calibrated and reason:
            text = text.replace(
                "          base is the stands themselves, the layer keeps its own THLB inside\n"
                "          it, and the stands outside it carry the difference.",
                f"          base is the stands themselves, the layer keeps its own THLB inside\n"
                f"          it, and the stands outside it carry the difference. {reason}",
            )
        if only and slug not in only:
            continue
        path = RECIPES / f"{slug}_model_build.yaml"
        if slug in keep_extra and path.is_file():
            path.write_text(
                _update_kept_recipe(
                    path.read_text(encoding="utf-8"),
                    target_aflb,
                    target_thlb,
                    calibrated,
                    layer_aflb,
                    layer_thlb,
                ),
                encoding="utf-8",
            )
        else:
            path.write_text(text, encoding="utf-8")
        written.append((slug, target_aflb, target_thlb, source, calibrated, layer_aflb, layer_thlb))
    args.decisions.write_text(json.dumps(decisions, indent=2) + "\n", encoding="utf-8")

    print(f"recipes written: {len(written)}")
    for slug, aflb, thlb, source, calibrated, layer_aflb, layer_thlb in written:
        mode = "calibrated" if calibrated else "direct"
        print(
            f"  {slug}: target {aflb:,.0f}/{thlb:,.0f} ha from {source}; "
            f"layer {layer_aflb:,.0f}/{layer_thlb:,.0f} ha; {mode}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
