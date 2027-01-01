# What can be checked?

The public replay begins with derived observations. It can reproduce software decisions, timings, comparisons and figures. It cannot independently verify the physical setup, compliance attestations, raw detector accuracy or November telemetry.

## Evidence chain

- Source snapshot for Stage 3V records and analysis: `fff54b5ab3a1b2e9b6e9c29c2a30bbb9f287a6a7` in the original research archive. [Source identifiers](data/source.json) record the protocol, policy and bundle fingerprints from the validation and robustness reports.
- [First public replay](https://github.com/katepkh/reachy-mini-attention-study/commit/6a35408dff177c236761614ba3bb179ebb92524f) contains the unchanged [decision inputs](data/observations.csv), [accepted schedule and reference outcomes](data/trials.csv) and [archived comparison rows](data/reference.csv). The latter two are reference exports. The scoring code uses only trial indices, conditions, marked headings and sample counts from the schedule. The tests check the recorded results.
- The [attempt ledger](data/attempt_ledger.csv) retains scheduled step, within-step attempt, condition and compliance outcomes. The three noncompliant recordings are excluded from both numerators and denominators. Their contents remain outside this release.
- [Detector update groups](data/updates.csv) support a retrospective check of reused measurements. They contain no frame identifiers or absolute timestamps and are never policy inputs.
- The [manifest](data/manifest.json) covers the public data files using SHA-256 with LF line endings. The tests verify it against the checkout. Matching identifiers establish consistency with this release only.

## Rebuild the extract with authorised source access

From the project root, pass the original evidence directory and a new destination outside the repository.

```bash
python tools/prepare_dataset.py /path/to/evidence ../reconstructed
```

The [extractor](tools/prepare_dataset.py) reads the Stage 3V progress list, numeric CSV files, compliance reviews and the validation and robustness reports. It checks the 18 accepted source files against the report, resets each clock to the first observation, applies the input quality filters and emits only four allowlisted files. Compare observations.csv, updates.csv, attempt_ledger.csv and source.json to the manifest. The archived trial outcomes and comparison rows remain separate checks on the reconstruction. Running the public study does not require the source archive.

## Rebuild the presentation

```bash
python figure.py
python explorer.py
python -m unittest discover -s tests -v
```

The plot shows the first proposed direction in each live trial. The three radii separate repeats at each marked position and carry no distance information. Maximum error includes every live proposal.

The generated SVG and the two identical HTML files are checked in CI. The same standalone HTML works offline in `results/explore.html` and on GitHub Pages in `docs/index.html`. Only the latter folder is used for the site. The PNG is a sharing copy. To render it with Node.js and sharp 0.35.5 available, run the following from the repository root. Font rendering can vary by platform.

```bash
node -e "require('sharp')('results/attention.svg').png({compressionLevel:9}).toFile('results/attention.png').then(()=>require('fs').copyFileSync('results/attention.png','docs/attention.png'))"
```
