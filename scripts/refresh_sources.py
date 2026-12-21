from __future__ import annotations
import hashlib, json, os, re, sys, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SOURCES = DATA / "sources"
DOS_URL = "https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html"
USCIS_URL = "https://www.uscis.gov/visabulletininfo"
HEADERS = {"User-Agent": "GreenCard360-VisaBulletinArchive/1.0 (public data archival; contact: repository maintainers)"}
TIMEOUT = 45

def get(url: str) -> requests.Response:
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def slug_month_year(text: str):
    m = re.search(r"Visa Bulletin\s+For\s+([A-Za-z]+)\s+(\d{4})", text, re.I)
    if not m:
        m = re.search(r"Visa Bulletin\s*[-–:]?\s*([A-Za-z]+)\s+(\d{4})", text, re.I)
    if not m:
        return None
    try:
        dt = datetime.strptime(f"{m.group(1)} {m.group(2)}", "%B %Y")
        return dt.strftime("%Y-%m")
    except ValueError:
        return None

def discover_dos():
    response = get(DOS_URL)
    soup = BeautifulSoup(response.text, "html.parser")
    found = {}
    for a in soup.find_all("a", href=True):
        label = " ".join(a.get_text(" ", strip=True).split())
        href = urljoin(DOS_URL, a["href"])
        combined = f"{label} {href}"
        # DOS archive link labels commonly use "Visa Bulletin For [Month] [Year]".
        month = slug_month_year(combined)
        if not month:
            continue
        if not urlparse(href).netloc.endswith("state.gov"):
            continue
        found[month] = {"month": month, "archive_page_url": href, "label": label}
    return response.url, found

def find_pdf_links(page_url: str):
    try:
        r = get(page_url)
        soup = BeautifulSoup(r.text, "html.parser")
        links = []
        for a in soup.find_all("a", href=True):
            href = urljoin(page_url, a["href"])
            label = a.get_text(" ", strip=True)
            if ".pdf" in href.lower() or "pdf" in label.lower():
                if urlparse(href).netloc.endswith("state.gov"):
                    links.append({"url": href, "label": label})
        # Some archive entries are already direct PDFs.
        if ".pdf" in page_url.lower():
            links.append({"url": page_url, "label": "PDF source"})
        return r.url, links
    except Exception as exc:
        return page_url, [{"error": str(exc)}]

def write_source(url: str, relpath: Path, force: bool):
    relpath.parent.mkdir(parents=True, exist_ok=True)
    if relpath.exists() and not force:
        old_hash = sha256(relpath.read_bytes())
        # Use a HEAD request when possible to avoid re-downloading unchanged PDFs.
        try:
            h = requests.head(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
            remote_tag = h.headers.get("ETag", "").strip('"')
            remote_modified = h.headers.get("Last-Modified")
            if remote_tag and remote_tag == old_hash:
                return {"path": str(relpath.relative_to(ROOT)), "sha256": old_hash, "changed": False, "url": url}
            # ETags are often not content hashes; download and hash for certainty.
        except Exception:
            pass
    r = get(url)
    content = r.content
    digest = sha256(content)
    changed = not relpath.exists() or sha256(relpath.read_bytes()) != digest
    if changed:
        relpath.write_bytes(content)
    return {"path": str(relpath.relative_to(ROOT)), "sha256": digest, "changed": changed, "url": r.url,
            "content_type": r.headers.get("Content-Type"), "bytes": len(content)}

def main():
    force = os.getenv("FORCE_REFRESH", "false").lower() == "true"
    now = datetime.now(timezone.utc).isoformat()
    index_path = DATA / "source-index.json"
    old = json.loads(index_path.read_text()) if index_path.exists() else {"bulletins": {}, "uscis": {}}
        dos_error = None
    try:
        dos_page_url, discovered = discover_dos()
    except requests.HTTPError as exc:
        if exc.response is None or exc.response.status_code != 403:
            raise
        dos_page_url, discovered, dos_error = DOS_URL, {}, "403: automated access blocked"
        print("::warning::travel.state.gov returned 403. Upload the PDF to data/sources/visa-bulletins/YYYY/YYYY-MM.pdf instead.")
    bulletins = old.get("bulletins", {})
    for month, item in sorted(discovered.items()):
        page_url, pdfs = find_pdf_links(item["archive_page_url"])
        entry = {**item, "archive_page_url": page_url, "pdf_sources": [], "discovered_at": bulletins.get(month, {}).get("discovered_at", now)}
        for i, pdf in enumerate(pdfs):
            if "url" not in pdf:
                entry["pdf_sources"].append(pdf)
                continue
            ext = ".pdf" if ".pdf" in pdf["url"].lower() else ".bin"
            rel = Path("data/sources/visa-bulletins") / month[:4] / f"{month}{'-' + str(i+1) if i else ''}{ext}"
            try:
                meta = write_source(pdf["url"], ROOT / rel, force)
                entry["pdf_sources"].append({**pdf, **meta})
            except Exception as exc:
                entry["pdf_sources"].append({**pdf, "error": str(exc)})
        bulletins[month] = entry

    # Keep an HTML snapshot of the USCIS designation page. Parsing the exact monthly
    # designation is intentionally a separate reviewed step; do not infer from labels.
    uscis_response = get(USCIS_URL)
    uscis_bytes = uscis_response.content
    uscis_rel = Path("data/sources/uscis/visabulletininfo.html")
    uscis_meta = write_source(USCIS_URL, ROOT / uscis_rel, force)
    old["bulletins"] = bulletins
    old["uscis"] = {"page_url": uscis_response.url, "snapshot": uscis_meta, "checked_at": now}
    old["dos"] = {"archive_url": dos_page_url, "checked_at": now, "error": dos_error}
    old["updated_at"] = now
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(old, indent=2, sort_keys=True) + "\n")

    status = {"last_checked_at": now, "dos_bulletins_discovered": len(discovered),
              "latest_discovered_month": max(discovered) if discovered else None,
              "uscis_page_checked": True, "dos_error": dos_error, "note": "Source discovery only; cutoff values are not verified/published by this job."}
    (DATA / "pipeline-status.json").write_text(json.dumps(status, indent=2) + "\n")
    print(json.dumps(status, indent=2))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Refresh failed safely: {exc}", file=sys.stderr)
        raise
