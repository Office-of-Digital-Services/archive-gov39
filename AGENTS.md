# Agent guide

## Repository

This repository is an archive of Governor Jerry Brown's website. `_site/` is
the checked-in, deployable site, not a build output to regenerate or clean.
It contains downloaded HTML, assets, and WordPress-era files; it is not a
running WordPress installation. Only `_site/` is deployed.

- Preserve historical content, URLs, filenames, and existing relative links
  unless the task specifically requires changing them.
- Make targeted changes. Many pages share copied markup or assets, so check
  the impact on other pages before changing shared files or doing bulk edits.
- Preserve existing file encoding and line endings when editing archive files.
- Some archived links, forms, scripts, and APIs point to external or original
  services. Do not assume they work locally or submit real data while testing.
- Some media uses Git LFS; check that assets are available before testing
  changes that depend on them.

## Development

- Put agent development scripts in `agent-scripts/`, outside `_site/`. Node.js
  may be used for development tooling; it is not a site runtime requirement.
- There is no documented build or automated test suite. For site changes,
  preview `_site/` as described in `README.md`, check the affected pages and
  assets, and run any relevant tests added with the change.
- Review `git diff --check` and the diff before finishing. Report any checks
  that could not be run or behavior that a static preview cannot verify.
- Merging to `dev` or `main` automatically deploys changes; see `README.md`.
