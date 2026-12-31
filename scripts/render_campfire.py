"""Render 12 weekly GitHub contribution totals as a cozy 16-bit pixel-art Campfire Ridge.
Zero external dependencies (Python standard library only).
"""

from datetime import date
from math import sqrt
from random import Random

DEFS = """
<defs>
  <clipPath id="frame"><rect width="1080" height="268" rx="20"/></clipPath>
  <linearGradient id="sky" x2="0" y2="1">
    <stop offset="0%" stop-color="#11132A"/>
    <stop offset="52%" stop-color="#1E2347"/>
    <stop offset="100%" stop-color="#35315E"/>
  </linearGradient>
  <radialGradient id="fireGlow">
    <stop offset="0%" stop-color="#FFBB44" stop-opacity=".62"/>
    <stop offset="55%" stop-color="#FF6B2B" stop-opacity=".22"/>
    <stop offset="100%" stop-color="#FF6B2B" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="emberGlow">
    <stop offset="0%" stop-color="#FFE680" stop-opacity=".85"/>
    <stop offset="100%" stop-color="#FF8833" stop-opacity="0"/>
  </radialGradient>
  <g id="star4">
    <path fill="#FFF4B8" d="M-2-8h4v6h6v4h-6v6h-4v-6h-6v-4h6Z"/>
  </g>
  <g id="firefly">
    <circle r="10" fill="url(#emberGlow)"/>
    <rect x="-2" y="-2" width="4" height="4" fill="#FFF7C2"/>
  </g>
  <style>
    @keyframes flicker {
      0%, 100% { transform: scaleY(1) scaleX(1); }
      35% { transform: scaleY(1.09) scaleX(0.95); }
      70% { transform: scaleY(0.94) scaleX(1.04); }
    }
    @keyframes emberRise {
      0% { transform: translateY(0px); opacity: .95; }
      70% { opacity: .85; }
      100% { transform: translateY(-34px); opacity: 0; }
    }
    @keyframes drift {
      0%, 100% { transform: translate(0px, 0px); opacity: .35; }
      50% { transform: translate(4px, -11px); opacity: 1; }
    }
    @keyframes twinkle {
      0%, 100% { opacity: .25; }
      50% { opacity: 1; }
    }
    .flame { animation: flicker 1.6s ease-in-out infinite; }
    .ember { animation: emberRise 2.8s ease-out infinite; }
    .fly { animation: drift 4.6s ease-in-out infinite; }
    .tw { animation: twinkle 2.8s ease-in-out infinite; }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
  </style>
</defs>
"""


def draw_pine_tree(x: int, base_y: int, scale: float, color: str) -> str:
    w1 = round(14 * scale)
    w2 = round(20 * scale)
    w3 = round(26 * scale)
    h = round(18 * scale)
    return (
        f'<g fill="{color}">'
        f'<rect x="{x - w1 // 2}" y="{base_y - h * 3}" width="{w1}" height="{h}"/>'
        f'<rect x="{x - w2 // 2}" y="{base_y - h * 2}" width="{w2}" height="{h}"/>'
        f'<rect x="{x - w3 // 2}" y="{base_y - h}" width="{w3}" height="{h + 6}"/>'
        f"</g>"
    )


def build_landscape() -> str:
    rng = Random(42)
    parts = ['<rect width="1080" height="268" fill="url(#sky)"/>']

    # Tiny starry sky pixels (kept clear of header text band y=20..52)
    for idx in range(64):
        x = rng.randrange(14, 1066)
        y = rng.randrange(62, 156)
        sz = rng.choice([2, 2, 3, 4])
        cls = ' class="tw"' if idx % 4 == 0 else ""
        delay = f' style="animation-delay:-{(idx * 0.7) % 3:.1f}s"' if cls else ""
        col = "#FFF6CC" if idx % 3 == 0 else "#C7D2FE"
        parts.append(
            f'<rect{cls}{delay} x="{x}" y="{y}" width="{sz}" height="{sz}" fill="{col}" opacity=".72"/>'
        )

    # Pixel Crescent Moon (open twilight sky right of date range)
    parts.append(
        '<g transform="translate(744 22) scale(1.15)">'
        '<path fill="#FFF2B2" d="M8 0h10v3h-5v3h-3v8h3v3h5v3H8v-3H4v-3H1V6h3V3h4Z"/>'
        "</g>"
    )

    # Layered dark pine forest silhouette along the horizon
    for tx in range(18, 1080, 44):
        parts.append(draw_pine_tree(tx, 198, rng.uniform(0.95, 1.55), "#1B2845"))
    for tx in range(0, 1080, 56):
        parts.append(draw_pine_tree(tx + 12, 206, rng.uniform(0.85, 1.3), "#152338"))

    # Floating cozy twilight fireflies
    for i in range(14):
        fx = rng.randrange(28, 1052)
        fy = rng.randrange(76, 168)
        parts.append(
            f'<g transform="translate({fx} {fy})">'
            f'<g class="fly" style="animation-delay:-{(i * 0.9) % 4.6:.1f}s">'
            f'<use href="#firefly"/></g></g>'
        )

    # Forest floor ridge + pixel grass rim
    parts.append('<rect x="0" y="198" width="1080" height="70" fill="#13222A"/>')
    parts.append('<rect x="0" y="196" width="1080" height="10" fill="#1F3E3B"/>')
    blades = []
    for gx in range(0, 1080, 8):
        bh = rng.choice([3, 6, 6, 9])
        blades.append(f"M{gx} 198v-{bh}h6v{bh}Z")
    parts.append(f'<path fill="#2E5E4E" d="{"".join(blades)}"/>')
    return "".join(parts)


def draw_campfire(index: int, count: int, peak: int) -> str:
    """Draws a single pixel-art stone campfire scaled to `count`."""
    parts = []

    # Crossed pixel firewood logs
    parts.append(
        '<g>'
        '<rect x="-20" y="-4" width="40" height="7" rx="1" fill="#5C2D16"/>'
        '<rect x="-18" y="-7" width="36" height="5" rx="1" fill="#7C3F1E"/>'
        '<rect x="-14" y="-8" width="28" height="3" fill="#9A5328"/>'
        "</g>"
    )

    # Stone ring pebbles (foreground)
    stones = [
        (-24, -1, 10, 8, "#64748B", "#94A3B8"),
        (-13, 1, 11, 8, "#475569", "#64748B"),
        (-1, 2, 11, 8, "#64748B", "#94A3B8"),
        (11, 1, 11, 8, "#475569", "#64748B"),
        (17, -1, 9, 8, "#64748B", "#94A3B8"),
    ]
    for sx, sy, sw, sh, dark, light in stones:
        parts.append(
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{dark}"/>'
            f'<rect x="{sx + 1}" y="{sy}" width="{sw - 3}" height="3" fill="{light}"/>'
        )

    if count <= 0:
        # Quiet week: warm sleeping red/orange embers
        parts.append(
            '<rect x="-9" y="-9" width="6" height="4" fill="#B45309"/>'
            '<rect x="2" y="-10" width="7" height="4" fill="#DC2626"/>'
            '<rect x="-3" y="-11" width="5" height="3" fill="#F59E0B" opacity=".8"/>'
        )
        return "".join(parts)

    safe_peak = max(1, peak)
    ratio = sqrt(count / safe_peak)
    flame_h = 18 + round(68 * ratio)
    half_w = 10 + round(8 * ratio)
    glow_r = 28 + round(34 * ratio)

    # Warm firelight halo
    parts.append(
        f'<circle cx="0" cy="{-flame_h * 0.45:.1f}" r="{glow_r}" fill="url(#fireGlow)"/>'
    )

    # Multi-layered tapered 16-bit pixel-art flickering flame with licking side tongues
    d1 = -((index * 0.37) % 1.6)
    s_x = 1.0 + 0.55 * ratio
    s_y = 0.85 + 1.85 * ratio
    flip = -1 if index % 2 == 1 else 1
    flame_h = round(29 * s_y)
    parts.append(
        f'<g class="flame" style="animation-delay:{d1:.2f}s">'
        f'<g transform="translate(0 -6) scale({flip * s_x:.2f} {s_y:.2f})">'
        # Outer crimson-orange tapered pixel flame
        '<path fill="#EA580C" d="'
        "M-11 0v-7h-2v-6h3v-4h2v3h2v-7h2v-4h2v-4h2v5h2v4h2v-3h2v5h2v5h-2v7h-1v4Z"
        '"/>'
        # Mid bright amber-orange body
        '<path fill="#F59E0B" d="'
        "M-8 0v-6h-1v-4h3v-5h2v-5h2v-4h2v5h2v5h2v-2h2v6h-2v6Z"
        '"/>'
        # Inner bright golden-yellow core
        '<path fill="#FDE047" d="'
        "M-5 0v-5h1v-5h2v-5h2v-3h1v4h2v5h1v9Z"
        '"/>'
        # Hot white-cream base spark
        '<path fill="#FFFBEB" d="M-3 0v-5h2v-4h2v4h2v5Z"/>'
        "</g></g>"
    )

    # Animated rising glowing embers
    ember_count = 1 if count < 8 else 2 if count < 24 else 3
    ember_offsets = [(-8, -flame_h - 4), (7, -flame_h + 6), (0, -flame_h - 14)]
    for e_idx in range(ember_count):
        ex, ey = ember_offsets[e_idx]
        ed = -((index * 0.7 + e_idx * 0.9) % 2.8)
        parts.append(
            f'<g class="ember" style="animation-delay:{ed:.2f}s">'
            f'<rect x="{ex}" y="{ey}" width="4" height="4" fill="#FDE047"/>'
            f"</g>"
        )

    # Peak week highlight: golden pixel stars!
    if count == peak and count > 0:
        parts.append(
            f'<g transform="translate(22 {-flame_h - 12}) scale(.65)"><use href="#star4"/></g>'
            f'<g transform="translate(-22 {-flame_h + 4}) scale(.48)"><use href="#star4"/></g>'
        )

    return "".join(parts)


def render(days: list[tuple[str, int]]) -> str:
    """`days` contains 84 ordered `(ISO_date, count)` pairs (12 weeks)."""
    if len(days) != 84:
        raise ValueError(f"Expected 84 days (12 weeks), got {len(days)}")

    totals = [sum(c for _, c in days[i : i + 7]) for i in range(0, 84, 7)]
    start = date.fromisoformat(days[0][0])
    end = date.fromisoformat(days[-1][0])
    interval = f"{start:%d %b} – {end:%d %b}"
    grand_total = sum(totals)
    peak = max(totals) if totals else 0

    desc = (
        f"Hoàng's 12-week Campfire Chronicles from {days[0][0]} to {days[-1][0]}. "
        f"{grand_total} contributions. Weekly totals: {', '.join(map(str, totals))}."
    )

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="268" '
        'viewBox="0 0 1080 268" role="img" aria-labelledby="title desc">',
        "<title id=\"title\">Hoàng's Campfire Chronicles</title>",
        f'<desc id="desc">{desc}</desc>',
        DEFS,
        '<g clip-path="url(#frame)">',
        build_landscape(),
        # Small pixel campfire icon beside header title
        '<g transform="translate(36 21) scale(1.25)">'
        '<path fill="#EA580C" d="M8 2h4v4h3v4h2v7H3v-7h2V6h3Z"/>'
        '<path fill="#F59E0B" d="M8 6h4v4h2v7H6v-7h2Z"/>'
        '<path fill="#FEF08A" d="M8 11h4v6H8Z"/>'
        '<rect x="2" y="17" width="16" height="4" fill="#7C3F1E"/>'
        "</g>",
        '<text x="72" y="45" font-family="Consolas,Menlo,monospace" fill="#FFF3D6" '
        'font-weight="bold" font-size="30" letter-spacing="-0.5">Campfire Chronicles</text>',
        f'<text x="540" y="44" font-family="Consolas,Menlo,monospace" fill="#C7D2FE" '
        f'font-size="21" text-anchor="middle">{interval}</text>',
        f'<text x="1044" y="45" font-family="Consolas,Menlo,monospace" fill="#FFD166" '
        f'font-size="24" font-weight="bold" text-anchor="end">{grand_total:,} commits</text>',
    ]

    for i, count in enumerate(totals):
        cx = 67 + 86 * i
        parts.append(f'<g transform="translate({cx} 200)">')
        parts.append(draw_campfire(i, count, peak))
        parts.append(
            f'<rect x="-22" y="21" width="44" height="26" rx="7" fill="#0B131E" opacity=".68"/>'
            f'<text y="40" font-family="Consolas,Menlo,monospace" fill="#FFE8B6" '
            f'font-size="19" font-weight="bold" text-anchor="middle">{count}</text>'
            "</g>"
        )

    parts.append("</g></svg>\n")
    return "\n".join(parts)
