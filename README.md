# GreenCard360 Journey V2 (starter)

A static, browser-local prototype for `https://greencard360.github.io/journey/`.

## Included
- Responsive dashboard shell and navigation
- USCIS JSON file import and paste-to-analyze
- Basic event extraction, filing-age calculation, milestone inference and event list
- Local browser persistence and JSON export
- Visa Bulletin profile fields (not yet connected to live bulletin data)
- Honest placeholders for cohort analytics, predictions, processing-time feeds and inventory data

## Privacy
Case JSON is parsed in the browser and saved to localStorage. Do not add real applicant data to this repository. This starter has no backend, no account system, no USCIS polling, and no external analytics.

## Deploy to GitHub Pages
1. Create a repository named `journey` under the `greencard360` GitHub account/organization (or provide the actual repository if it already exists).
2. Upload the contents of this ZIP to the repository root.
3. In GitHub, open **Settings → Pages** and select **GitHub Actions** as the build/deployment source.
4. Push to `main`. The included workflow deploys the static site.
5. Confirm the site at `https://greencard360.github.io/journey/`.

If this is a project site hosted from a different repository or custom Pages setup, verify the base URL and Pages settings before deploying.

## Important
This is a functional starter, not a production immigration analytics engine. Event-code interpretation is intentionally conservative. Do not treat inferred stages as official USCIS determinations. Predictions and cohort comparisons are not implemented until validated datasets and methodology are available. GreenCard360 is independent and not affiliated with USCIS or DHS.
