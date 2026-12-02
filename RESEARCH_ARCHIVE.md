# Data Science Research Method archive

The complete original archive is published as a GitHub Release asset.

[Download Data Science Research Method.zip](https://github.com/Danny2501-python/Physical-Activity-Monitoring-Reasearch/releases/download/research-method-cff08cbf5964/Data.Science.Research.Method.zip)

GitHub normalizes the download filename to `Data.Science.Research.Method.zip`. Its bytes match the original `Data Science Research Method.zip`.

Original archive SHA-256

`cff08cbf596403bc9ae7c807fa86ad7dad233ccb174abf3fadf4093f99365556`

The release workflow verifies the complete archive byte-for-byte before publishing it. It preserves the original reports, notebook variants, dataset archive, recordings, filenames and ZIP metadata.

The primary notebook is available as [Report 2.ipynb](Report%202.ipynb), and the report as [Report 2.pdf](Report%202.pdf). Supporting research files are under `archive-files/`.

The large recordings are downloaded from the [PAMAP2 source at UCI](https://doi.org/10.24432/C5NW2H), checked against the SHA-256 values from the original research archive, and combined with the research-specific files. The reconstruction recipe also verifies each compressed ZIP payload.

Reiss, A. (2012). PAMAP2 Physical Activity Monitoring [Dataset]. UCI Machine Learning Repository. DOI 10.24432/C5NW2H. UCI lists the dataset under CC BY 4.0.

## Reconstruct locally

Run with Python 3.11 or newer and a network connection.

```sh
python3 scripts/rebuild_research_archive.py --work-dir /tmp/pamap2-research
```

The expected result is the original ZIP with the checksum above. The GitHub Actions workflow performs the same verification and publishes only after all checks pass.
