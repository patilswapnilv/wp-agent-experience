# GitHub Pages

The Pages site presents the project, both studies, and the live-web pilot downloads. It is built from `site/index.html` and an explicit five-file allowlist in `scripts/build-pages.py`. It does not publish the rest of the repository or upload the project source tree as a Pages artifact.

## Preview locally

```sh
python3 scripts/build-pages.py /tmp/wpai-pages-preview
python3 -m http.server 8000 --directory /tmp/wpai-pages-preview
```

Use a fresh output directory. Open `http://localhost:8000/` for the project page and follow **Read the findings** to the pilot report.

## Release

Set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**. The workflow validates pull requests targeting `develop` or `main`; it only deploys on a qualifying push to `main` or a manual run from `main`. If the repository's `github-pages` environment has branch protection, keep it restricted to `main`. The workflow run records the deployed URL once it succeeds. Promote `develop` through the normal release PR before expecting a public site.

To add a future cohort, put the evidence in its own versioned results folder and deliberately add its intended public files to the allowlist. Keep methods, model IDs, and launch failures visible alongside the results.
