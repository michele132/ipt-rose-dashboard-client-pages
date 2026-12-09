# ipt-rose-dashboard-client-pages
Rose Insurance client portal pages (served by the IPT Cloudflare portal at /clients/rose/).

- `rose-fqsnsolqpisoaaiogrcg.html` – Rose Client Dashboard
- `files/producer-report.html` – Rose Producer Report (opened from the Sales Reports button). Keep only ONE .html file at the top level: the portal sync requires it.
- `files/` – Client Library downloads
- `snapshot/` – copy of the Claude dashboard content and data the pages are built from
- `scripts/build.py` – rebuilds both pages from `snapshot/` (`python3 scripts/build.py snapshot`)

Updated every weekday morning by Claude's "Rose portal GitHub publish" scheduled task.
