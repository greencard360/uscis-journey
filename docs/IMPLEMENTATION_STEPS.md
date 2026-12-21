# Install steps

1. Download and unzip `greencard360_github_visa_refresh_v1.zip`.
2. Copy all files and folders inside it into the root of your existing `uscis-journey` repository. Merge folders; do not delete your existing website.
3. Commit and push to the repository's default branch (`main`).
4. In GitHub, open **Settings → Actions → General → Workflow permissions**.
5. Select **Read and write permissions** and save.
6. Open **Actions → Visa Bulletin Source Refresh → Run workflow**.
7. Review the run logs. It should discover archive entries and create files under `data/sources/` and `data/extracted/`.
8. Leave the six-hour schedule enabled. Future published bulletins will be discovered on the next successful run.
9. Check **Actions** if a run fails; the existing dataset is retained on discovery errors.

## What is not yet automated

This version does not automatically convert PDF table layouts into verified cutoff rows. It archives official source files and extracts text, but the structured cutoff parser must be calibrated against actual PDFs from different historical eras and validated against each source before publishing. This is intentional to prevent incorrect priority-date analytics.

## Optional: make repository public

GitHub Pages generally needs a public repository on plans with free Pages access. The repository can remain private if your plan supports private Pages. Do not place personal immigration documents, receipt numbers, or sensitive user profiles in the public repository.
