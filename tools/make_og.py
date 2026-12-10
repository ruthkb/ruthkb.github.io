"""Render the 1200x630 social-preview cards into assets/og/ with headless Chrome.

Run from the site root while `python -m http.server 8765 --bind 127.0.0.1` is serving it:
    python tools/make_og.py [slug ...]
"""
import json, os, subprocess, sys, tempfile, urllib.parse
from PIL import Image

CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
BASE = "http://127.0.0.1:8765"
T = lambda cls, text: f'<span class="{cls}">{text}</span>'

CARDS = {
    "home": dict(kicker="SAP BTP · AI agents · evals", title="AI agents for ERP that you can measure and trust.",
                 grid=[{"src": "/assets/img/pets/thumb.webp"}, {"src": "/assets/img/libras/thumb.webp"},
                       {"src": "/assets/img/slashdot/thumb.webp", "contain": True}, {"src": "/assets/img/art/thumb.webp", "contain": True}]),
    "work": dict(kicker="SAP BTP · open source · client work", title="Tools and client work for SAP and AI agents",
                 term=[T("c", "# open-source tools"), T("k", "sap-cap-agent-harness") + "  agents on CAP", T("k", "mcp-sap-odata") + "          safe OData", T("k", "sap-ai-evals-starter") + "   evals in CI", T("k", "sap-notes-api") + "          note trees", "", T("c", "# client work, by industry"), "manufacturing · education · payments", "airport · gas distribution"]),
    "research": dict(kicker="Research · then and now", title="Computer vision and ML from UFMG, rebuilt next to today's methods",
                 grid=[{"src": "/assets/img/pets/thumb.webp"}, {"src": "/assets/img/libras/thumb.webp"},
                       {"src": "/assets/img/slashdot/thumb.webp", "contain": True}, {"src": "/assets/img/art/thumb.webp", "contain": True}]),
    "sap-cap-agent-harness": dict(kicker="Open source · SAP CAP + SAPUI5", title="A harness that makes coding agents reliable on SAP CAP",
                 term=[T("c", "# every edit, then before you commit"), T("k", "npm run gates"), "  check:model   " + T("k", "ok"), "  lint:cds      " + T("k", "ok"), "  lint:ui5      " + T("k", "ok"), "  test          " + T("k", "ok"), "  test:ui       " + T("k", "ok"), "", T("w", '"code":"LOAN_LIMIT_REACHED"')]),
    "mcp-sap-odata": dict(kicker="Open source · MCP · OData V2/V4", title="An MCP server that lets agents query SAP OData safely",
                 term=[T("c", "### odata_query"), '{"select":["ShipCountri"]}', T("e", "Invalid query for Orders:"), '- Unknown field "ShipCountri".', '  Did you mean ' + T("k", '"ShipCountry"') + '?', "", T("c", "read-only by default"), T("c", "checked against $metadata")]),
    "sap-ai-evals-starter": dict(kicker="Open source · evals for SAP AI", title="Evals for AI that fills SAP document fields",
                 term=[T("k", "Baseline check: PASSED"), "", "field_accuracy      " + T("k", "≤ 2.0 pts ✓"), "out_of_list_rate    " + T("k", "≤ 0.0% ✓"), "invented_value_rate " + T("k", "≤ 3.0 pts ✓"), "cost_usd.per_case   " + T("k", "≤ 25% ✓"), "", T("c", "synthetic sample run")]),
    "sap-notes-api": dict(kicker="Open source · SAP Notes · REST", title="SAP Notes as a REST API, with prerequisite trees",
                 term=[T("c", "GET /api/note/{id}/tree-preconditions"), "", T("w", "Note F") + "  the note you want", "├─ " + T("w", "Note D"), "│  ├─ Note A", "│  └─ Note B", "└─ " + T("w", "Note E"), "   └─ Note C", "", T("k", "order: A B C D E F")]),
    "pet-action-recognition": dict(kicker="Research · 2013 → 2026", title="Recognising what a pet is doing",
                 then="92.3%", thenLabel="2013 · published", now="54% → 78%", nowLabel="2026 · re-run", img="/assets/img/pets/block-burying.webp"),
    "libras-action-recognition": dict(kicker="Research · 2015 → 2026", title="Translating Brazilian Sign Language",
                 then="89.2%", thenLabel="2015 · published", now="85.6%", nowLabel="2026 · same data, re-run", img="/assets/img/libras/thumb.webp"),
    "slashdot-zoo-signs": dict(kicker="Research · 2014 → 2026", title="Friend or foe in a social network",
                 then="76.8%", thenLabel="2014 · reported", now="0.72 → 0.918", nowLabel="2026 · foe AUC", img="/assets/img/slashdot/thumb.webp", contain=True),
    "art-movement-recognition": dict(kicker="Research · 2015 → rebuild in progress", title="Which art movement is this painting?",
                 then="66.4%", thenLabel="2015 · reported", now="Coming soon", nowLabel="2026 · re-run", img="/assets/img/art/thumb.webp", contain=True),
}

def main():
    os.makedirs("assets/og", exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        only = sys.argv[1:]
        for slug, card in CARDS.items():
            if only and slug not in only:
                continue
            png = os.path.join(tmp, slug + ".png")
            url = f"{BASE}/tools/og-card.html#" + urllib.parse.quote(json.dumps(card))
            subprocess.run([CHROME, "--headless=new", f"--user-data-dir={os.path.join(tmp, 'prof')}", "--hide-scrollbars",
                            "--window-size=1200,630", "--force-device-scale-factor=1", "--virtual-time-budget=4000",
                            f"--screenshot={png}", url], check=True, capture_output=True)
            Image.open(png).convert("RGB").crop((0, 0, 1200, 630)).save(f"assets/og/{slug}.jpg", quality=86, optimize=True, progressive=True)
            print(slug, os.path.getsize(f"assets/og/{slug}.jpg") // 1024, "KB")

if __name__ == "__main__":
    sys.exit(main())
