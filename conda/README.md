# Building and publishing the Conda package

Heterograph is packaged as `noarch: python`: build and publish it once on either
Linux or macOS. The same package supports Python 3.11 and newer on platforms
where its dependencies are available. Conda chooses the appropriate graph-tool
build when installing. Conda-forge does not currently provide graph-tool for
Intel macOS.

From the repository root, create and activate the build environment:

```bash
conda env create -f conda/environment.yml
conda activate conda-build
```

After authenticating with `anaconda login`, build and upload the package:

```bash
bash conda/publish-conda-builds.sh
```

The upload uses the currently authenticated Anaconda account and replaces an
existing package with the same version and build. The script does not purge the
Conda build cache. It disables sharded metadata by default to avoid metadata
download errors; set `CONDA_REPODATA_USE_SHARDS=true` to override this. To build
and publish in separate steps, run:

```bash
bash conda/conda.env.build
bash conda/conda.env.publish
```

The recipe is in `conda/recipe/`. Test the package on each target platform even
though it only needs to be built once.
