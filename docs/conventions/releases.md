# Releases and citation

- **Version numbers** follow [Semantic Versioning 2.0.0](https://semver.org/) as `vMAJOR.MINOR.PATCH`:
  MINOR for new results, PATCH for corrections, MAJOR for changes to formats that break
  earlier uses of the data.
- **Release notes** list the ledger IDs added or changed, grouped as *Added*, *Changed*,
  *Fixed*, in the style of [Keep a Changelog](https://keepachangelog.com/).
- **Archiving**: each release is archived by [Zenodo](https://zenodo.org/), which issues a DOI.
  Its metadata comes from `.zenodo.json`.
- **Citation**: `CITATION.cff` follows [Citation File Format 1.2](https://citation-file-format.github.io/)
  and is updated with each release.
- **Notes** for each release are kept in `docs/releases/vMAJOR.MINOR.PATCH.md` and copied into
  the GitHub release; Zenodo archives the release and returns its DOI, which is then added to
  `CITATION.cff` and the README.
- **Side developments** are filed as [layout.md](layout.md#side-developments) says and listed in
  the release notes.
