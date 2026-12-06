#!/usr/bin/env python3
"""Generate clean, deterministic SVG header banners and footers for project READMEs."""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

THEMES: dict[str, dict[str, str]] = {
    "slate": {
        "bg": "#0F172A",
        "surface": "#1E293B",
        "border": "#334155",
        "title": "#F8FAFC",
        "subtitle": "#94A3B8",
        "grid": "#1E293B",
    },
    "light": {
        "bg": "#F8FAFC",
        "surface": "#FFFFFF",
        "border": "#CBD5E1",
        "title": "#0F172A",
        "subtitle": "#475569",
        "grid": "#E2E8F0",
    },
}


def render_banner_svg(title: str, subtitle: str, accent: str, theme_name: str, badge: str) -> str:
    palette = THEMES.get(theme_name, THEMES["slate"])
    safe_title = escape(title[:56])
    safe_sub = escape(subtitle[:96])
    safe_accent = escape(accent)
    safe_badge = escape(badge[:28])

    badge_block = ""
    if safe_badge:
        badge_w = max(84, len(safe_badge) * 8 + 28)
        badge_block = (
            f'<rect x="64" y="40" width="{badge_w}" height="28" rx="14" '
            f'fill="{palette["surface"]}" stroke="{safe_accent}" stroke-width="1.5"/>\n'
            f'  <text x="{64 + badge_w / 2:.1f}" y="58" text-anchor="middle" '
            f'font-family="Inter, Segoe UI, system-ui, sans-serif" font-size="12" '
            f'font-weight="600" fill="{safe_accent}">{safe_badge}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 260" width="1200" height="260" fill="none">
  <defs>
    <pattern id="btb-grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="{palette["grid"]}" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1200" height="260" rx="18" fill="{palette["bg"]}"/>
  <rect width="1200" height="260" rx="18" fill="url(#btb-grid)" opacity="0.65"/>
  <rect x="1" y="1" width="1198" height="258" rx="17" stroke="{palette["border"]}" stroke-width="2"/>
  <rect x="0" y="36" width="6" height="188" rx="3" fill="{safe_accent}"/>
  {badge_block}
  <text x="64" y="128" font-family="Inter, Segoe UI, system-ui, sans-serif" font-size="46" font-weight="700" letter-spacing="-0.02em" fill="{palette["title"]}">{safe_title}</text>
  <text x="64" y="172" font-family="Inter, Segoe UI, system-ui, sans-serif" font-size="21" font-weight="400" fill="{palette["subtitle"]}">{safe_sub}</text>
  <circle cx="1090" cy="130" r="56" fill="{palette["surface"]}" stroke="{palette["border"]}" stroke-width="2"/>
  <path d="M1066 130L1082 146L1114 114" stroke="{safe_accent}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


def render_footer_svg(title: str, note: str, accent: str, theme_name: str) -> str:
    palette = THEMES.get(theme_name, THEMES["slate"])
    safe_title = escape(title[:48])
    safe_note = escape(note[:88])
    safe_accent = escape(accent)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 96" width="1200" height="96" fill="none">
  <rect width="1200" height="96" rx="14" fill="{palette["bg"]}" stroke="{palette["border"]}" stroke-width="1.5"/>
  <rect x="28" y="32" width="6" height="32" rx="3" fill="{safe_accent}"/>
  <text x="50" y="54" font-family="Inter, Segoe UI, system-ui, sans-serif" font-size="18" font-weight="600" fill="{palette["title"]}">{safe_title}</text>
  <text x="1164" y="53" text-anchor="end" font-family="Inter, Segoe UI, system-ui, sans-serif" font-size="14" font-weight="500" fill="{palette["subtitle"]}">{safe_note}</text>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate SVG header banner and footer.")
    parser.add_argument("--title", required=True, help="Project title.")
    parser.add_argument("--subtitle", default="Built with verified architecture and zero-slop craft.", help="Short subtitle.")
    parser.add_argument("--footer-note", default="Verified, sanitized & documented", help="Right-aligned footer note.")
    parser.add_argument("--badge", default="PRODUCTION READY", help="Pill badge text.")
    parser.add_argument("--accent", default="#38BDF8", help="Hex accent color.")
    parser.add_argument("--theme", choices=sorted(THEMES.keys()), default="slate", help="Color theme.")
    parser.add_argument("--out-dir", default="assets", help="Output directory for banner.svg and footer.svg.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "banner.svg").write_text(
        render_banner_svg(args.title, args.subtitle, args.accent, args.theme, args.badge),
        encoding="utf-8",
    )
    (out_dir / "footer.svg").write_text(
        render_footer_svg(args.title, args.footer_note, args.accent, args.theme),
        encoding="utf-8",
    )
    print(f"Generated {out_dir / 'banner.svg'} and {out_dir / 'footer.svg'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
