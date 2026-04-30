# Docker Image Downloader

This project pulls Docker image names, saves each image as a downloadable archive, and uploads the output from GitHub Actions.

## What it does

1. Accepts one or more Docker image names.
2. Runs `docker pull` for each image.
3. Runs `docker save` and stores the result as a `.tar.gz` archive.
4. Writes a manifest with the created files.
5. Publishes the archives as a GitHub Release asset in the workflow.

## Local usage

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
docker-image-downloader hello-world alpine:3.20 \
  --output-dir downloads
```

You can also read image names from a file:

```bash
docker-image-downloader --images-file images.txt
```

The input parser accepts comma, space, and newline separated image names.

## GitHub Actions

The repository includes a manual workflow:

- `.github/workflows/download-images.yml`

By default it downloads `hello-world` so you can smoke-test the workflow quickly.
Each manual run creates a release named `Docker Image Archives <run number>` and uploads the archives there.

## Notes

1. The archives are saved as `.tar.gz` files.
2. The output directory is created automatically.
3. The workflow uploads the result as an artifact, which you can download from the run page.
