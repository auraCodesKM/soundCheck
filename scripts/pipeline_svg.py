"""Generate docs/pipeline.svg: the nine stages, the three gates, and the clip counts.

Laid out by hand; edit the coordinates below and rerun `python3 scripts/pipeline_svg.py`.
Colours follow the reader's light or dark theme through a media query inside the SVG.
"""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 920, 436
BW, BH = 176, 58

STYLE = """
.box{fill:#ffffff;stroke:#d0d7de}.acc{stroke:#c2410c;stroke-width:1.5}.dash{stroke-dasharray:4 3}
.t{fill:#1f2328;font:600 13px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
.s{fill:#59636e;font:11px ui-monospace,"SF Mono",Menlo,Consolas,monospace}
.l{fill:#59636e;font:11.5px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
.lane{fill:#8c959f;font:600 10.5px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;letter-spacing:.06em}
.lane,.l{paint-order:stroke;stroke:#ffffff;stroke-width:5px;stroke-linejoin:round}.rule{stroke:#e5e7eb}.w{fill:none;stroke:#8c959f;stroke-width:1.25}.ah{fill:#8c959f}
.wa{stroke:#c2410c}.aha{fill:#c2410c}
@media (prefers-color-scheme:dark){.box{fill:#161b22;stroke:#3d444d}.acc{stroke:#fb923c}
.t{fill:#e6edf3}.s,.l{fill:#9198a1}.lane{fill:#6e7681}.lane,.l{stroke:#0d1117}.rule{stroke:#262c36}.w{stroke:#6e7681}
.ah{fill:#6e7681}.wa{stroke:#fb923c}.aha{fill:#fb923c}}
"""

LANES = [  # (label, y of the rule above the lane)
    ("ACQUIRE AND FILTER · NO API CREDITS SPENT · DASHED = MODEL CALL", 0),
    ("TRANSCRIBE AND REVIEW · PAID CALLS CACHED, EVERY CLIP HEARD", 150),
    ("BUILD AND PUBLISH", 300),
]

# id: (x, y, title, subtitle, style)
BOXES = {
    "sources": (40, 52, "Sources", "config/sources.yaml", ""),
    "fetch": (260, 52, "s01 fetch", "CC BY flag or drop", "acc"),
    "segment": (480, 52, "s02 segment", "silero VAD", ""),
    "qc": (700, 52, "s03 acoustic QC", "SNR · clip · loudness", "acc"),
    "stt": (40, 202, "s04 transcribe", "Sarvam STT · cached", "dash"),
    "verify": (260, 202, "s05 verify", "language · confidence", ""),
    "review": (480, 202, "s06 human review", "listen · fix · log", "acc"),
    "norm": (40, 352, "s07 normalize", "24 kHz · −23 LUFS", ""),
    "emotion": (260, 352, "s08 emotion", "Sarvam LLM · text", "dash"),
    "build": (480, 352, "s09 build", "manifest + checksums", ""),
    "publish": (700, 352, "Publish", "Hugging Face · Kaggle", ""),
}

# (points, label, label x, label y, anchor, accent)
WIRES = [
    ([(216, 81), (260, 81)], "", 0, 0, "middle", False),
    ([(436, 81), (480, 81)], "", 0, 0, "middle", False),
    ([(656, 81), (700, 81)], "640", 678, 74, "middle", False),
    ([(788, 110), (788, 128), (22, 128), (22, 231), (40, 231)], "558 pass, before any paid call", 458, 121, "middle", True),
    ([(216, 231), (260, 231)], "", 0, 0, "middle", False),
    ([(436, 231), (480, 231)], "558", 458, 224, "middle", False),
    ([(568, 260), (568, 278), (22, 278), (22, 381), (40, 381)], "555 accepted", 348, 271, "middle", True),
    ([(216, 381), (260, 381)], "", 0, 0, "middle", False),
    ([(436, 381), (480, 381)], "", 0, 0, "middle", False),
    ([(656, 381), (700, 381)], "", 0, 0, "middle", False),
]


def svg() -> str:
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           'role="img" aria-label="Soundcheck pipeline">',
           f"<style>{STYLE}</style>",
           '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" '
           'orient="auto"><path class="ah" d="M0 0L8 4L0 8z"/></marker>'
           '<marker id="aa" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" '
           'orient="auto"><path class="aha" d="M0 0L8 4L0 8z"/></marker></defs>']
    for _, y in LANES:
        if y:
            out.append(f'<line class="rule" x1="24" y1="{y}" x2="{W - 24}" y2="{y}"/>')
    for pts, label, lx, ly, anchor, acc in WIRES:
        d = " ".join(f"{x},{y}" for x, y in pts)
        out.append(f'<polyline class="w{" wa" if acc else ""}" points="{d}" '
                   f'marker-end="url(#{"aa" if acc else "a"})"/>')
        if label:
            out.append(f'<text class="l" x="{lx}" y="{ly}" text-anchor="{anchor}">{escape(label)}</text>')
    for label, y in LANES:  # after the wires, so the label halo masks any wire crossing it
        out.append(f'<text class="lane" x="40" y="{y + 30}">{escape(label)}</text>')
    for x, y, title, sub, style in BOXES.values():
        out.append(f'<rect class="box {style}" x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6"/>')
        out.append(f'<text class="t" x="{x + 14}" y="{y + 24}">{escape(title)}</text>')
        out.append(f'<text class="s" x="{x + 14}" y="{y + 43}">{escape(sub)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    Path(__file__).resolve().parent.parent.joinpath("docs/pipeline.svg").write_text(svg())
