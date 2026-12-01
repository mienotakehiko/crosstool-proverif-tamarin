# Releases and versions of the paper

The paper cites this repository by its address and names the release `v1.0` in its data availability statement. A release fixes one state of the repository, and this page relates the releases to the versions of the manuscript. The paper names no commit hash, because the repository changes whenever a review of the paper asks for a further measurement, and every later state receives a release of its own.

## Releases

| Release | Version of the manuscript | Content | Archive |
| --- | --- | --- | --- |
| `v1.0` | Manuscript as submitted to *Cryptography* (MDPI) | The series G to K and V1 to V7 of the paper, the three follow-ups of series V1, the follow-up of series V2 on the random models, the follow-up of V1 and V2 on the linear encoding with the probe of its axiom and the probe with GSVerif, the rerun of the wall-clock records of V1, V2 and V4 under the monotonic runner, the benchmark comparison of series V6 with its follow-up on the exporter build B3, the counts of the comparisons that Corollary 1 covers and the check of five premises of Lemma 2 | none yet |

Each release is a Git tag. Its release page in the repository states the date, the full identifier of the commit and the path of the inventory. A row of this table exists as soon as the corresponding state is ready, and the tag follows when the manuscript version goes to the journal. The paper names the release `v1.0`, so this tag has to exist before the submission.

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

A later change adds a release and a row to the table and moves no existing tag. If a change affects a number of the paper, the row names the manuscript version that reports the new number. The states before the first release carry no tag, and the history of the branch `main` holds them.

## Citation

The file [`CITATION.cff`](../CITATION.cff) identifies the repository. A citation of a result should name the paper and the release.
