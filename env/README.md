# Environment records

| Path | Content |
| --- | --- |
| [`fixed-ccs26/runtime.json`](fixed-ccs26/runtime.json) | Image identifier, pinned Tamarin and ProVerif commits and the hashes of the tools in the container image of the series X0, X1, X2 and K |
| [`fixed-ccs26/Dockerfile.eval.upstream`](fixed-ccs26/Dockerfile.eval.upstream) | Dockerfile of the translation artifact from which the image derives |
| [`ec2-96g/environment.txt`](ec2-96g/environment.txt) | Cloud host of the seven runs at 96 GiB in series L, with 16 processors, 126,757 MB of memory and the tool versions |
| [`ec2-96g/instance-type.md`](ec2-96g/instance-type.md) | Instance type `r7i.4xlarge` of that host, with the management events of the instance and the intervals that contain the seven runs |
| [`validation-host/environment.txt`](validation-host/environment.txt) | WSL2 host of the validation series, with 8 processors, 58.9 GiB of memory, which the record prints as `58Gi`, and the tool versions |

The field `binary_rebuild_verified` of `runtime.json` is false. The image of the runs carries the recorded tool hashes, and no rebuild has confirmed these binaries bit for bit.

Each model set of the validation series also holds a file `results/environment.json` with the host, the limits and the tool versions of its run.

## Units of memory

The paper states every memory quantity in GiB, and 1 GiB equals 1,024 MiB. The records of this repository count in binary units as well and write them in several ways. The table relates the two.

| Record | Notation of the record | Value in the paper |
| --- | --- | --- |
| Line `memory` of [`ec2-96g/environment.txt`](ec2-96g/environment.txt) | 126757 MB, counted in binary units ([`ec2-96g/instance-type.md`](ec2-96g/instance-type.md)) | 123.8 GiB |
| Field `memory` of the files `results/environment.json` of the validation series | 61720168 to 61720176 kB of `/proc/meminfo`, each of 1,024 bytes | 58.9 GiB |
| Field `rss_max_mb` of a Tamarin record of the validation series | Sampled `VmRSS` in kB of 1,024 bytes, divided by 1,024 | The field divided by 1,024, for example 43761 as 42.74 GiB |
| Heap option `-M` of the runtime system of Tamarin, for example `16g`, `56g` and `64m` | Multiples of 1,024 bytes | 16 GiB, 56 GiB and 0.0625 GiB |
| Option `--memory 8192` of the evaluation scripts of the translation artifact | The scripts print `Memory: 8192MB`, and this repository does not hold the definition of their unit | About 8 GiB |
