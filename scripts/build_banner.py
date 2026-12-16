"""Regenerates assets/banner.svg with all text outlined (no font dependencies)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from svgtext import INTER_BOLD, MONO, text

OUT = Path(__file__).parent.parent / "assets" / "banner.svg"
TAGLINE = "builds weird things that actually work"
tag_w = MONO.width(TAGLINE, 21)          # real width, so the type-on clip fits exactly
tag_end = 80 + tag_w + 2

def code_line(x, y, parts, size=14):
    out, cx = [], x
    for s, col in parts:
        out.append(text(MONO, s, size, cx, y, col))
        cx += MONO.width(s, size)
    return "\n    ".join(out)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" width="1200" height="300" role="img" aria-label="Aarush — builds weird things that actually work">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b0820"/><stop offset="0.55" stop-color="#241b52"/><stop offset="1" stop-color="#14122e"/>
    </linearGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#c4b5fd"/><stop offset="0.5" stop-color="#f0abfc"/><stop offset="1" stop-color="#67e8f9"/>
      <animate attributeName="x1" values="0;0.4;0" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="orb1"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0.55"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <radialGradient id="orb2"><stop offset="0" stop-color="#22d3ee" stop-opacity="0.35"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#fff" stroke-opacity="0.045"/></pattern>
    <clipPath id="typeclip"><rect x="80" y="196" width="0" height="40"><animate attributeName="width" values="0;{tag_w+4:.0f};{tag_w+4:.0f};0" keyTimes="0;0.45;0.9;1" dur="7s" repeatCount="indefinite"/></rect></clipPath>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>

  <rect width="1200" height="300" fill="url(#bg)"/>
  <rect width="1200" height="300" fill="url(#grid)"/>

  <circle r="220" fill="url(#orb1)" cy="90"><animate attributeName="cx" values="180;420;180" dur="14s" repeatCount="indefinite"/></circle>
  <circle r="260" fill="url(#orb2)" cy="240"><animate attributeName="cx" values="1020;780;1020" dur="17s" repeatCount="indefinite"/></circle>

  <g fill="#fff">
    <circle cx="640" cy="40" r="1.6"><animate attributeName="opacity" values="0.1;1;0.1" dur="3s" repeatCount="indefinite"/></circle>
    <circle cx="760" cy="90" r="1.2"><animate attributeName="opacity" values="1;0.1;1" dur="4s" repeatCount="indefinite"/></circle>
    <circle cx="900" cy="50" r="1.8"><animate attributeName="opacity" values="0.2;1;0.2" dur="5s" repeatCount="indefinite"/></circle>
    <circle cx="1060" cy="110" r="1.3"><animate attributeName="opacity" values="1;0.2;1" dur="3.5s" repeatCount="indefinite"/></circle>
    <circle cx="1130" cy="40" r="1.5"><animate attributeName="opacity" values="0.1;0.9;0.1" dur="6s" repeatCount="indefinite"/></circle>
    <circle cx="560" cy="120" r="1.1"><animate attributeName="opacity" values="0.9;0.1;0.9" dur="4.5s" repeatCount="indefinite"/></circle>
    <circle cx="980" cy="200" r="1.4"><animate attributeName="opacity" values="0.1;1;0.1" dur="5.5s" repeatCount="indefinite"/></circle>
    <circle cx="700" cy="250" r="1.2"><animate attributeName="opacity" values="1;0.1;1" dur="3.2s" repeatCount="indefinite"/></circle>
  </g>

  <g transform="translate(80 52)"><circle r="6" fill="#ff5f57"/><circle cx="20" r="6" fill="#febc2e"/><circle cx="40" r="6" fill="#28c840"/></g>
  {text(MONO, "~/aarush — zsh", 13, 140, 57, "#a5b4fc", extra='fill-opacity="0.7"')}

  {text(MONO, "$ ", 18, 80, 112, "#67e8f9")}
  {text(MONO, "whoami", 18, 80 + MONO.width("$ ", 18), 112, "#e0e7ff")}

  <g filter="url(#glow)">{text(INTER_BOLD, "Aarush", 84, 78, 182, "url(#name)", ls=-2)}</g>

  <g clip-path="url(#typeclip)">{text(MONO, TAGLINE, 21, 80, 224, "#c7d2fe")}</g>
  <rect x="80" y="206" width="11" height="24" fill="#f0abfc"><animate attributeName="x" values="82;{tag_end:.0f};{tag_end:.0f};82" keyTimes="0;0.45;0.9;1" dur="7s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>

  <g transform="translate(790 70)">
    <rect width="340" height="160" rx="14" fill="#0b0820" fill-opacity="0.65" stroke="#8b5cf6" stroke-opacity="0.45"/>
    {code_line(22, 34, [("const", "#c084fc"), (" ", "#fff"), ("stack", "#e0e7ff"), (" = [", "#94a3b8")])}
    {code_line(42, 62, [('"C++"', "#86efac"), (", ", "#94a3b8"), ('"Rust"', "#86efac"), (", ", "#94a3b8"), ('"Python"', "#86efac"), (",", "#94a3b8")])}
    {code_line(42, 88, [('"TypeScript"', "#86efac"), (", ", "#94a3b8"), ('"Kotlin"', "#86efac")])}
    {code_line(22, 114, [("];", "#94a3b8")])}
    {code_line(22, 140, [("// always shipping ", "#64748b")])}
    <rect x="{22 + MONO.width("// always shipping ", 14):.1f}" y="128" width="8" height="14" fill="#67e8f9"><animate attributeName="fill-opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>
  </g>

  <rect x="0" y="296" width="1200" height="4" fill="url(#name)"/>
</svg>
'''
OUT.write_text(svg)
print("wrote", OUT, len(svg), "bytes")
