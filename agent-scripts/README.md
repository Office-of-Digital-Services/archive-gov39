# Agent scripts

Place repository development scripts for agents here, outside the deployed
`_site/` directory. Node.js is available as an option for development tooling;
no Node.js project or dependencies are currently required.

When adding a script, document its purpose, prerequisites, invocation, and any
files it changes. Prefer focused, repeatable operations and validate changes to
the archive before deploying them.

## Canonical URLs and sitemap

With Python 3.9 or later, run `python3 agent-scripts/update-canonicals.py` from
the repository root to update HTML canonical links for the production domain
and regenerate `_site/sitemap.xml`. Existing canonical relationships are
preserved, so pages canonicalized to another page are not listed separately.
The archived RSS feed and JSON API response are excluded. Use `--check` to
verify that the pages and sitemap are up to date without modifying files.

## Root-relative URLs

With Python 3, run `python3 agent-scripts/root-relative-urls.py` to convert
relative HTML link and resource attributes, inline CSS URLs, and stylesheet
`url()` references to root-relative paths. External URLs, fragment-only links,
query-only links, scripts, the archived RSS feed, and the JSON API response
are left unchanged. Use `--check` to report pending changes without writing,
and `python3 agent-scripts/test-root-relative-urls.py` to run the focused tests.
