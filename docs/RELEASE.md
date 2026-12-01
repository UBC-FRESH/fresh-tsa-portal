# BC-scale release process

The release bundle turns the validated TSA set into a pinned, verifiable
artefact. It is lightweight: the compiled datasets stay in
`tsa-instances-consistent`, and the release manifest pins them by path, git
commit and source-file checksum.

## Build

```bash
make release
```

The default release is `bc-scale-v1.1`, the even-flow-fidelity release. It
runs `scripts/build_bc_scale_release.py --version $(RELEASE)`:

1. runs the provenance gate (`audit_instance_provenance.py --check`);
2. reads the 35 validated instances from `data/tsr/instance_provenance_audit.csv`;
3. simulates each base-case schedule with `ws4 simulate` for 200 years and
   records initial, minimum and ending managed stock;
4. writes the provincial rollup and the release files;
5. writes `SHA256SUMS`.

Use `--skip-simulate` for a fast metadata-only rebuild.

## Verify

```bash
make release-check
```

This runs `scripts/verify_bc_scale_release.py --release releases/$(RELEASE)`.
It checks the release checksums, gate report, counts, feasibility flags,
provincial totals and — when the sibling instance repository is checked out —
the per-instance source-file checksums.

## Bundle contents

```text
releases/bc-scale-v1.1/
  README.md
  release_manifest.json
  provincial_summary.json
  provincial_summary.md
  validated_instances.csv
  gate_report.txt
  SHA256SUMS
```

## Tag

After the release files are committed:

```bash
git tag -a bc-scale-v1.1 -m "BC-scale v1.1: even-flow-fidelity release"
git push origin bc-scale-v1.1
```

Tag both repositories:

- `fresh-tsa-portal` — release bundle, ledger, portal page.

`bc-scale-v1` remains the original base-case release. `bc-scale-v1.1` rebuilds
34 seeds with transition-aware accounting so the realized harvest tracks the
published profile within 5%. TSA 07 keeps its validated even-flow run because
the accurate accounting shows the 513k profile is not sustainable in the late
periods.
- `tsa-instances-consistent` — the 35 validated datasets and manifests.

## CI

`.github/workflows/ci.yml` runs `ruff`, the test suite and
`verify_bc_scale_release.py --skip-instance-files`. The verifier fails the build
if the gate, counts, feasibility flags or release checksums regress.

## Release policy

- Only `base_case_status: validated` instances enter the release.
- Screening-only instances (TSA 46/47) are reported but excluded.
- The release is a base-case reproduction, not an AAC determination.
- Changing an instance requires rebuilding the release and bumping the version.
