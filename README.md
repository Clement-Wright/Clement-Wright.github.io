# Clement Wright — public portfolio

Canonical website: https://clement-wright.github.io/

This repository contains the approved static portfolio deployment package. The site retains five backgrounds: Space, Damascus, Ripple, Brain, and Feedback.

## Pinned website snapshot

The 95 website files come from the dist directory of source commit e667f5f0ee99f40399f5a7412d75e85f8202830d, with Git tree 008b316e942ff840b23293bad775c880b8c6d879. The editable source and its history are not included in this deployment repository.

The site.zip archive contains those exact files plus an empty .nojekyll file. The site.sha256 manifest verifies all 96 files.

## Publishing

Set GitHub Pages to use GitHub Actions. The workflow at .github/workflows/pages.yml runs on pushes to main and can also be run manually. It extracts the archive into _site, checks every file against the manifest, and publishes only that directory using GitHub's official Pages actions.

## Licenses and attribution

Existing asset licenses and attribution notices are preserved in the website package. This publication does not add or change a license.
