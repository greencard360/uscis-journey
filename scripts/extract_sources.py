from pathlib import Path
import fitz, json, hashlib, re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "data/sources"
OUT_ROOT = ROOT / "data/extracted"
OUT_ROOT.mkdir(parents=True, exist_ok=True)

def main():
    results = []
    for pdf in SOURCE_ROOT.rglob("*.pdf"):
        rel = pdf.relative_to(SOURCE_ROOT)
        out = OUT_ROOT / rel.with_suffix(".txt")
        out.parent.mkdir(parents=True, exist_ok=True)
        doc = fitz.open(pdf)
        pages = []
        for n, page in enumerate(doc, 1):
            pages.append(f"\\n\\n===== PAGE {n} =====\\n" + page.get_text("text", sort=True))
        text = "".join(pages)
        out.write_text(text, encoding="utf-8")
        results.append({"source": str(pdf.relative_to(ROOT)), "extracted": str(out.relative_to(ROOT)),
                        "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
                        "pages": len(doc), "characters": len(text)})
    html = SOURCE_ROOT / "uscis/visabulletininfo.html"
    if html.exists():
        soup = BeautifulSoup(html.read_text(errors="replace"), "html.parser")
        text = soup.get_text("\\n", strip=True)
        (OUT_ROOT / "uscis-visabulletininfo.txt").write_text(text, encoding="utf-8")
        results.append({"source": str(html.relative_to(ROOT)), "extracted": "data/extracted/uscis-visabulletininfo.txt"})
    (OUT_ROOT / "extraction-index.json").write_text(json.dumps(results, indent=2) + "\\n")
    print(f"Extracted {len(results)} source artifacts.")

if __name__ == "__main__":
    main()
