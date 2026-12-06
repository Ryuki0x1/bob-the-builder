#!/usr/bin/env python3
"""Generate animated retro SVG header banners and footers for project READMEs."""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

THEMES: dict[str, dict[str, str]] = {
    "retro": {
        "bg": "#070B14",
        "surface": "#0F172A",
        "border": "#1E293B",
        "title": "#F8FAFC",
        "subtitle": "#94A3B8",
        "grid": "#13203A",
        "scanline": "#38BDF8",
        "secondary": "#22D3EE",
        "heart": "#F43F5E",
    },
    "slate": {
        "bg": "#0B1120",
        "surface": "#111827",
        "border": "#334155",
        "title": "#F8FAFC",
        "subtitle": "#94A3B8",
        "grid": "#1E293B",
        "scanline": "#38BDF8",
        "secondary": "#38BDF8",
        "heart": "#F43F5E",
    },
    "light": {
        "bg": "#F8FAFC",
        "surface": "#FFFFFF",
        "border": "#CBD5E1",
        "title": "#0F172A",
        "subtitle": "#475569",
        "grid": "#E2E8F0",
        "scanline": "#0284C7",
        "secondary": "#0284C7",
        "heart": "#E11D48",
    },
}


def render_banner_svg(
    title: str,
    subtitle: str,
    accent: str,
    theme_name: str,
    prompt_tag: str = "",
) -> str:
    palette = THEMES.get(theme_name, THEMES["retro"])
    safe_title = escape(title[:48])
    safe_sub = escape(subtitle[:88])
    safe_accent = escape(accent)
    safe_prompt = escape(prompt_tag[:44]) if prompt_tag else f"~/projects/{escape(title.lower().replace(' ', '-')[:24])}"

    # Retro pixel equalizer blocks along the bottom edge
    eq_blocks = []
    for i in range(18):
        x = 56 + i * 26
        delay = f"{(i % 6) * 0.22:.2f}s"
        color = safe_accent if i % 3 != 0 else palette["secondary"]
        eq_blocks.append(
            f'<rect x="{x}" y="226" width="16" height="5" rx="1.5" fill="{color}" opacity="0.25">'
            f'<animate attributeName="opacity" values="0.2;0.95;0.2" dur="1.8s" begin="{delay}" repeatCount="indefinite"/>'
            f"</rect>"
        )
    eq_svg = "\n  ".join(eq_blocks)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 260" width="1200" height="260" fill="none">
  <defs>
    <pattern id="btb-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{palette["grid"]}" stroke-width="1"/>
    </pattern>
    <pattern id="btb-scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="4" y2="0" stroke="{palette["scanline"]}" stroke-width="1" stroke-opacity="0.06"/>
    </pattern>
    <linearGradient id="sweep-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{palette["secondary"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{palette["secondary"]}" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="{palette["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="frame-clip">
      <rect width="1200" height="260" rx="18"/>
    </clipPath>
  </defs>

  <g clip-path="url(#frame-clip)">
    <rect width="1200" height="260" rx="18" fill="{palette["bg"]}"/>
    <rect width="1200" height="260" fill="url(#btb-grid)"/>
    <rect width="1200" height="260" fill="url(#btb-scan)"/>

    <!-- Sweeping CRT blueprint beam -->
    <rect x="-240" y="0" width="240" height="260" fill="url(#sweep-grad)">
      <animate attributeName="x" from="-240" to="1200" dur="5.5s" repeatCount="indefinite"/>
    </rect>

    <!-- Retro terminal header bar -->
    <rect x="0" y="0" width="1200" height="40" fill="{palette["surface"]}" opacity="0.92"/>
    <line x1="0" y1="40" x2="1200" y2="40" stroke="{palette["border"]}" stroke-width="1.5"/>
    <circle cx="34" cy="20" r="6" fill="#EF4444"/>
    <circle cx="56" cy="20" r="6" fill="#F59E0B"/>
    <circle cx="78" cy="20" r="6" fill="#22C55E"/>
    <text x="104" y="25" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" fill="{palette["subtitle"]}">{safe_prompt}</text>

    <!-- Main retro headline + blinking block cursor -->
    <text x="56" y="120" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="44" font-weight="800" fill="{safe_accent}" opacity="0.22">&gt; {safe_title}</text>
    <text x="54" y="118" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="44" font-weight="800" letter-spacing="-0.02em" fill="{palette["title"]}">&gt; {safe_title}</text>
    <rect x="54" y="140" width="52" height="4" rx="2" fill="{safe_accent}">
      <animate attributeName="width" values="52;140;52" dur="3.6s" repeatCount="indefinite"/>
    </rect>
    <text x="56" y="182" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="19" font-weight="500" fill="{palette["subtitle"]}">{safe_sub}</text>
    <rect x="56" y="196" width="11" height="18" rx="2" fill="{palette["secondary"]}">
      <animate attributeName="opacity" values="1;1;0;0" dur="1.05s" repeatCount="indefinite"/>
    </rect>
    <text x="76" y="210" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" fill="{palette["secondary"]}" opacity="0.85">READY</text>

    {eq_svg}

    <!-- Custom BTB Hard-Hat & Terminal Emblem -->
    <g transform="translate(970, 56)">
      <circle cx="96" cy="96" r="82" fill="{palette["surface"]}" stroke="{palette["border"]}" stroke-width="2"/>
      <circle cx="96" cy="96" r="72" stroke="{palette["secondary"]}" stroke-width="1.5" stroke-dasharray="10 8" opacity="0.65">
        <animateTransform attributeName="transform" type="rotate" from="0 96 96" to="360 96 96" dur="22s" repeatCount="indefinite"/>
      </circle>
      <!-- Hard Hat -->
      <path d="M56 84C56 61.909 73.909 44 96 44C118.091 44 136 61.909 136 84V88H56V84Z" fill="{safe_accent}"/>
      <rect x="46" y="85" width="100" height="11" rx="5.5" fill="#FBBF24"/>
      <rect x="88" y="38" width="16" height="47" rx="4" fill="#FDE68A"/>
      <!-- Retro Code Visor -->
      <rect x="58" y="102" width="76" height="40" rx="8" fill="{palette["bg"]}" stroke="{palette["secondary"]}" stroke-width="2.5"/>
      <path d="M74 115L84 122L74 129" stroke="{palette["secondary"]}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="92" y="125" width="20" height="4" rx="2" fill="{safe_accent}">
        <animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/>
      </rect>
    </g>
  </g>
  <rect x="1" y="1" width="1198" height="258" rx="17" stroke="{palette["border"]}" stroke-width="2"/>
</svg>
"""


def render_footer_svg(
    title: str,
    author: str,
    accent: str,
    theme_name: str,
) -> str:
    palette = THEMES.get(theme_name, THEMES["retro"])
    safe_title = escape(title[:42])
    safe_author = escape(author[:36])
    safe_accent = escape(accent)

    # Animated retro pixel equalizer on left
    bars = []
    for idx in range(5):
        x = 34 + idx * 10
        delay = f"{idx * 0.16:.2f}s"
        bars.append(
            f'<rect x="{x}" y="34" width="6" height="20" rx="2" fill="{safe_accent if idx % 2 == 0 else palette["secondary"]}">'
            f'<animate attributeName="height" values="8;24;8" dur="1.4s" begin="{delay}" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="40;32;40" dur="1.4s" begin="{delay}" repeatCount="indefinite"/>'
            f"</rect>"
        )
    bars_svg = "\n  ".join(bars)

    right_signature = ""
    if safe_author:
        right_signature = f"""
  <g transform="translate(918, 0)">
    <text x="96" y="50" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="16" font-weight="600" fill="{palette["subtitle"]}">Made with</text>
    <g transform="translate(116, 45)">
      <path d="M0 11 C-7 5 -12 0 -12 -5 C-12 -9 -8.5 -11 -5 -11 C-2.2 -11 -0.6 -9.4 0 -7.8 C0.6 -9.4 2.2 -11 5 -11 C8.5 -11 12 -9 12 -5 C12 0 7 5 0 11 Z" fill="{palette["heart"]}">
        <animateTransform attributeName="transform" type="scale" values="0.90;1.12;0.90" dur="1.3s" repeatCount="indefinite"/>
      </path>
    </g>
    <text x="138" y="50" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="16" font-weight="700" fill="{palette["title"]}">by {safe_author}</text>
  </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 88" width="1200" height="88" fill="none">
  <defs>
    <pattern id="btb-footer-scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="4" y2="0" stroke="{palette["scanline"]}" stroke-width="1" stroke-opacity="0.06"/>
    </pattern>
  </defs>
  <rect width="1200" height="88" rx="14" fill="{palette["bg"]}"/>
  <rect width="1200" height="88" rx="14" fill="url(#btb-footer-scan)"/>
  <rect x="1" y="1" width="1198" height="86" rx="13" stroke="{palette["border"]}" stroke-width="1.5"/>
  {bars_svg}
  <text x="98" y="51" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="18" font-weight="700" fill="{palette["title"]}">{safe_title}</text>
  {right_signature}
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate animated retro SVG header banner and footer.")
    parser.add_argument("--title", required=True, help="Project title.")
    parser.add_argument("--subtitle", default="Autonomous end-to-end project orchestrator.", help="Short subtitle.")
    parser.add_argument("--prompt-tag", default="", help="Terminal path/tag shown in banner top bar.")
    parser.add_argument("--author", default="Ryuki", help="Author signature for footer ('Made with heart by <author>').")
    parser.add_argument("--accent", default="#F59E0B", help="Hex accent color.")
    parser.add_argument("--theme", choices=sorted(THEMES.keys()), default="retro", help="Color theme.")
    parser.add_argument("--out-dir", default="assets", help="Output directory for banner.svg and footer.svg.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "banner.svg").write_text(
        render_banner_svg(args.title, args.subtitle, args.accent, args.theme, args.prompt_tag),
        encoding="utf-8",
    )
    (out_dir / "footer.svg").write_text(
        render_footer_svg(args.title, args.author, args.accent, args.theme),
        encoding="utf-8",
    )
    print(f"Generated animated retro {out_dir / 'banner.svg'} and {out_dir / 'footer.svg'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
