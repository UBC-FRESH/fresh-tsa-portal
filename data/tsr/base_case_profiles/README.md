# TSR base-case profiles

These files encode the published base-case harvest profile for each TSA on a
200-year, annual-offset horizon. Every profile carries:

- the source AAC rationale URL;
- the source page;
- a 200-element annual `annual_m3` vector;
- the 10-year target convention used by the WS4 runs.

The vectors were extracted from the latest rationale in
`tsa23-tsr-instance/metadata/tsr/tsa_documents.json`. Values were read from the
document text. Figure-only profiles will be added through `figrecover` with
explicit crop/calibration provenance.

TSA 48 has no completed AAC rationale in the document registry; its July 2020
data package describes the base-case scenario but does not publish a numeric
harvest profile. It is intentionally absent until a source profile is found.

TSA 23 and TSA 26 are included after their source pages were verified directly.
