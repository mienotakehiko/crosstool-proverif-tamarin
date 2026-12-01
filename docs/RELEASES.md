# Releases and versions of the paper

The paper names the release `v1.0` and its archive in its data availability statement. A release fixes one state of the repository, and this page relates the releases to the versions of the manuscript, to their commits and to their archives.

## Releases

| Release | Version of the manuscript | Commit | Archive | Content |
| --- | --- | --- | --- | --- |
| `v1.0` of 1 December 2026 | Manuscript as submitted to *Cryptography* (MDPI) | `89feb0d114260974db86a25f3d672bed5f98739c` | [10.5281/zenodo.24711388](https://doi.org/10.5281/zenodo.24711388) | The series G to K and V1 to V7 of the paper, the three follow-ups of series V1, the follow-up of series V2 on the random models, the follow-up of V1 and V2 on the linear encoding with the probe of its axiom and the probe with GSVerif, the rerun of the wall-clock records of V1, V2 and V4 under the monotonic runner, the benchmark comparison of series V6 with its follow-up on the exporter build B3, the counts of the comparisons that Corollary 1 covers and the check of five premises of Lemma 2 |

Each release is a Git tag. Its release page in the repository states the date, the full identifier of the commit and the path of the inventory.

## Archive

Zenodo archives every release of this repository. The DOI in the table identifies the archive of one release, and the paper cites this DOI for the state that it reports. The DOI [10.5281/zenodo.24711387](https://doi.org/10.5281/zenodo.24711387) stands for all releases and leads to the latest one.

## Identify a state

The tag determines the commit. The inventory [`registry/repository-files.tsv`](../registry/repository-files.tsv) of that commit states the size and the SHA-256 hash of every other file, and the checks compare the files with the inventory.

```bash
git clone https://github.com/mienotakehiko/crosstool-proverif-tamarin
cd crosstool-proverif-tamarin
git checkout v1.0
git rev-parse HEAD
bash scripts/check_all.sh
```

The command `git rev-parse HEAD` prints the identifier of the commit, which equals the identifier on the release page.

## Later changes

A change of a record, a script, a model, an input or a count adds a release and a row to the table and moves no existing tag. If a change affects a number of the paper, the row names the manuscript version that reports the new number. A change of the documents alone adds none. The first commit after `v1.0` is such a change. It records the archive of `v1.0` in this page, in [`README.md`](../README.md) and in [`CITATION.cff`](../CITATION.cff), adds a table of memory units to [`env/README.md`](../env/README.md) and states the memory of the validation host with one decimal in [`REPRODUCTION.md`](REPRODUCTION.md). It differs from the release `v1.0` in these five documents and in their lines of the inventory alone. The states before the first release carry no tag, and the history of the branch `main` holds them.

## Citation

The file [`CITATION.cff`](../CITATION.cff) identifies the repository and names the DOI of all releases. A citation of a result should name the paper and the release with its DOI.
