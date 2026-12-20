# GitHub Pages

The Pages site presents the project’s origin, hypothesis, evidence, roadmap, and tools. Its landing page (`site/index.html`) and research reports share `site/research.css`. The published evidence uses explicit per-cohort allowlists in `scripts/build-pages.py`. It does not publish the rest of the repository or upload the project source tree as a Pages artifact.

## Preview locally

The docs are rendered at build time from `site/docs-manifest.json`; the listed Markdown remains the source of truth. Add new public guides deliberately to the manifest, and update PR path triggers if they live outside the existing watched directories. Do not add runtime controls, fixtures, or private notes to the catalog.

```sh
python3 -m venv .venv-pages
.venv-pages/bin/python -m pip install --require-hashes --only-binary=:all: -r site/docs-requirements.txt
.venv-pages/bin/python scripts/build-pages.py /tmp/wpai-pages-preview
python3 -m http.server 8000 --directory /tmp/wpai-pages-preview
```

Use a fresh output directory. Open `http://localhost:8000/` for the project page and select **OpenAI prompts and data downloads** in the **Upstream proposals and data** section. Use **Docs** to open the handbook and check the downloadable kit. For a rebuild, use a new output directory.

## Release

Set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**. The workflow validates pull requests targeting `develop` or `main`; every push to `main` and manual runs from `main` can deploy. Deployment jobs share one queue, and an older run skips deployment if `main` has moved. Every new `main` head gets a build so skipping an old run does not strand a Pages update. If the repository's `github-pages` environment has branch protection, keep it restricted to `main`. The workflow run records the deployed URL once it succeeds. Promote `develop` through the normal release PR before expecting a public site.

### If a build fails

The handbook and benchmark pages ship as one Pages artifact. A dependency install or rendering failure stops the upload and leaves the previous live deployment intact. Fix the failing input on the current branch, rebuild into a fresh output directory, and let the verified release workflow redeploy from `main`.

### Add a benchmark cohort

1. Put the review-ready evidence in its own versioned directory under `benchmarks/results/`.
2. In `scripts/build-pages.py`, map that source directory to a stable public output prefix under `benchmarks/` and list only the files intended for publication. If source Markdown links use repository-relative versioned paths, map them to the corresponding public paths at build time.
3. Add the source directory to the pull-request path filter in `.github/workflows/pages.yml`. The push trigger already covers every `main` update; keep it unfiltered.
4. Link the cohort from `site/index.html`, build into a fresh directory, and verify the rendered links and downloads. Keep methods, model IDs, and launch failures visible alongside the results.
