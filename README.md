# Docker Image Downloader

This project pulls Docker image names, saves each image as a downloadable archive, and uploads the output from GitHub Actions.

## What it does

1. Accepts one or more Docker image names.
2. Runs `docker pull --platform ...` for each image and platform.
3. Runs `docker save` and stores the result as a `.tar.gz` archive.
4. Writes a manifest with the created files.
5. Publishes the archives as GitHub Release assets in the workflow.

## Local usage

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
docker-image-downloader hello-world alpine:3.20 \
  --platforms linux/amd64,linux/arm64 \
  --output-dir downloads
```

You can also read image names from a file:

```bash
docker-image-downloader --images-file images.txt --platforms linux/amd64,linux/arm64
```

The input parser accepts comma, space, and newline separated image names.
The `--platforms` flag accepts the same separators, so you can download `linux/amd64`, `linux/arm64`, and other targets in one run.

## GitHub Actions

The repository includes a manual workflow:

- `.github/workflows/download-images.yml`

By default it downloads `hello-world` so you can smoke-test the workflow quickly.
Each manual run creates a release named `Docker Image Archives <run number>` and uploads the archives there.
The workflow defaults to `linux/amd64,linux/arm64` and lets you add more platforms when needed.

## Docker Hub login (optional)

Use this to pull private images or to avoid Docker Hub pull limits.

1. In Docker Hub, go to Account settings > Personal access tokens and create a token with read access.
2. In your GitHub repository, open **Settings > Secrets and variables > Actions**.
3. On the **Secrets** tab, click **New repository secret** and add two secrets:
   - `DOCKERHUB_USERNAME`: your Docker Hub user name.
   - `DOCKERHUB_TOKEN`: the access token from step 1 (use a token, not your password).
4. Run the workflow again. If `DOCKERHUB_USERNAME` is set, the workflow runs `docker login` before it downloads the images. If it is not set, the login step is skipped.

Never write the user name or token in the workflow file or in the code.

## Notes

1. The archives are saved as `.tar.gz` files.
2. The output directory is created automatically.
3. The workflow uploads the result as an artifact, which you can download from the run page.
