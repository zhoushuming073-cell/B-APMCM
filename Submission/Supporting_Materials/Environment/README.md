# Reproduction environments

| Workflow | Environment | Evidence grade |
| --- | --- | --- |
| Support verification, numeric register, seven H1/H2 figures and unit tests | Windows CPython 3.13.7, [exact lock](../requirements.lock.txt); CPU | R3 for figure and unit-test workflows |
| Selected Q2.1/Q2.2 replay | Same Windows environment, CPU; BLAS threads set to 1 by the driver | See the [verification report](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md) for prior exact replay; this branch separately verifies numeric agreement |
| Integrated H1/H2 numerical replay | Linux CPython 3.13.5 with fork, [locked core](../Source_Code/experiments/delivery_validation_h1_h2/requirements.linux-core.lock.txt); CPU | Prior isolated R3 for the selected core using repacked local wheels. Current migration rechecks the compact output and Windows figure layer |
| Original E2/E6 complete runners | Full original sources unavailable | R0 for the original runners; independent replacements have archived executed comparisons |
| Manuscript | Tectonic/LaTeX; archived compiled reading copy and separate source listing generation | Historical 15-page base recompiled; current H1/H2 manuscript pending |

A network connection or a wheel cache is needed for installation. The Windows lock pins the installed runtime, including indirect packages. Use the exact [Linux lock](../Source_Code/experiments/delivery_validation_h1_h2/requirements.linux-core.lock.txt) when claiming numerical equivalence to that environment. No GPU is used. Raw input path is a command argument. The four H2 clock specifications use recorded integer seeds 20261128–20261131; V2 uses its archived simulation settings. [Clock and seed provenance](../Mathematical_Models/H1_H2_Delivery_Validation.md) · [Commands](../REPRODUCIBILITY.md)
