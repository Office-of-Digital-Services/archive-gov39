# archive-gov39

This repository contains the archive of Governor Jerry Brown's website.

`_site/` contains the checked-in site and is the only directory deployed. There
is no build step documented for the archive.

## Local preview

With Python 3 installed, run this from the repository root:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open <http://127.0.0.1:8000/>. This serves static files only; it does not
reproduce server-side functionality or external services. Stop it with Ctrl+C.

See [AGENTS.md](AGENTS.md) for agent guidance and
[agent-scripts/](agent-scripts/) for development scripts.

Merging to the `dev` or `main` branch automatically deploys changes.

## DEV

- **Site:** [www.dev-gov39.archive.gov.ca.gov](https://www.dev-gov39.archive.gov.ca.gov)
- **Repo:** [Office-of-Digital-Services/archive-gov39](https://github.com/Office-of-Digital-Services/archive-gov39/tree/dev) - `dev` branch
- **Pipeline:** [CDT.GO.ARCHIVE.GOV.CA.GOV/archive-gov39-dev-ci](https://calenterprise.visualstudio.com/CDT.GO.ARCHIVE.GOV.CA.GOV/_build?definitionId=1317)
- **Releases:** [CDT.GO.ARCHIVE.GOV.CA.GOV/dev-archive39-devsa-cd](https://calenterprise.visualstudio.com/CDT.GO.ARCHIVE.GOV.CA.GOV/_release?_a=releases&view=mine&definitionId=7)
- **StorageAccount:** `sacdtpubarchivecagov39dev`

## Production

- **Site:** [www.gov39.archive.gov.ca.gov](https://www.gov39.archive.gov.ca.gov/)
- **Repo:** [Office-of-Digital-Services/archive-gov39](https://github.com/Office-of-Digital-Services/archive-gov39/)
- **Pipeline:** [CDT.GO.ARCHIVE.GOV.CA.GOV/archive-gov39-ci](https://calenterprise.visualstudio.com/CDT.GO.ARCHIVE.GOV.CA.GOV/_build?definitionId=1319)
- **Releases:** [CDT.GO.ARCHIVE.GOV.CA.GOV/prod-archive39-prodsa-cd](https://calenterprise.visualstudio.com/CDT.GO.ARCHIVE.GOV.CA.GOV/_release?_a=releases&view=mine&definitionId=8)
- **Storage Account:** `sacdtpubarchivecagov39`
