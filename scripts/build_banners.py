"""Generate animated 16-bit pixel-art Day & Night SVG hero banners for @Hoangg06sv.
Zero external dependencies (Python standard library only).
Produces crisp, lightweight, GitHub-safe animated SVGs (`banner-day.svg` & `banner-night.svg`).
"""

from pathlib import Path
from random import Random

# ---------------------------------------------------------------------------
# Custom 9-row chunky 16-bit pixel font (ascenders 0..6, x-height 2..6, descenders 7..8)
# ---------------------------------------------------------------------------
FONT: dict[str, list[str]] = {
    "h": [
        "##....",
        "##....",
        "#####.",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "......",
        "......",
    ],
    "o": [
        "......",
        "......",
        ".####.",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
        "......",
        "......",
    ],
    "a": [
        "......",
        "......",
        ".####.",
        "....##",
        ".#####",
        "##..##",
        ".#####",
        "......",
        "......",
    ],
    "n": [
        "......",
        "......",
        "#####.",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "......",
        "......",
    ],
    "g": [
        "......",
        "......",
        ".#####",
        "##..##",
        "##..##",
        ".#####",
        "....##",
        "##..##",
        ".####.",
    ],
    "d": [
        "....##",
        "....##",
        ".#####",
        "##..##",
        "##..##",
        "##..##",
        ".#####",
        "......",
        "......",
    ],
    "y": [
        "......",
        "......",
        "##..##",
        "##..##",
        "##..##",
        ".#####",
        "....##",
        "##..##",
        ".####.",
    ],
    "@": [
        ".#####.",
        "##...##",
        "##.####",
        "##.##.#",
        "##.####",
        "##.....",
        ".#####.",
        ".......",
        ".......",
    ],
    "H": [
        "##..##",
        "##..##",
        "##..##",
        "######",
        "##..##",
        "##..##",
        "##..##",
        "......",
        "......",
    ],
    "0": [
        ".####.",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
        "......",
        "......",
    ],
    "6": [
        ".####.",
        "##....",
        "#####.",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
        "......",
        "......",
    ],
    "s": [
        "......",
        "......",
        ".#####",
        "##....",
        ".####.",
        "....##",
        "#####.",
        "......",
        "......",
    ],
    "v": [
        "......",
        "......",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
        "..##..",
        "......",
        "......",
    ],
}


def merge_cells_to_path(cells: set[tuple[int, int]], ox: float, oy: float, unit: float) -> str:
    """Convert grid `(gx, gy)` cells into a compact run-length-merged SVG path `d` string."""
    if not cells:
        return ""
    by_row: dict[int, list[int]] = {}
    for gx, gy in cells:
        by_row.setdefault(gy, []).append(gx)
    cmds: list[str] = []
    u = unit
    for gy in sorted(by_row):
        xs = sorted(by_row[gy])
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1:
                prev = x
            else:
                w = (prev - start + 1) * u
                px = ox + start * u
                py = oy + gy * u
                cmds.append(f"M{px:.1f} {py:.1f}h{w:.1f}v{u:.1f}h-{w:.1f}Z")
                if x is not None:
                    start = prev = x
    return "".join(cmds)


def render_sprite(
    grid: list[str],
    palette: dict[str, str],
    ox: float,
    oy: float,
    unit: float,
) -> str:
    """Render an ASCII pixel sprite into compact per-color `<path>` elements."""
    by_color: dict[str, set[tuple[int, int]]] = {}
    for gy, row in enumerate(grid):
        for gx, ch in enumerate(row):
            if ch in palette:
                by_color.setdefault(palette[ch], set()).add((gx, gy))
    parts: list[str] = []
    for color, cells in by_color.items():
        d = merge_cells_to_path(cells, ox, oy, unit)
        if d:
            parts.append(f'<path fill="{color}" d="{d}"/>')
    return "".join(parts)


def render_pixel_text(
    text: str,
    cx: float,
    top_y: float,
    unit: float,
    fill_ref: str,
    outline_color: str,
    extrude_color: str,
    highlight_color: str,
    gap: int = 1,
    extrude_depth: int = 1,
) -> str:
    """Render crisp 3D-outlined pixel-art text centered at `cx`."""
    fg: set[tuple[int, int]] = set()
    cursor_x = 0
    for ch in text:
        glyph = FONT[ch]
        gw = len(glyph[0])
        for gy, row in enumerate(glyph):
            for gx, px in enumerate(row):
                if px == "#":
                    fg.add((cursor_x + gx, gy))
        cursor_x += gw + gap
    total_cols = cursor_x - gap
    ox = cx - (total_cols * unit) / 2.0

    extrude: set[tuple[int, int]] = set()
    for d_y in range(1, extrude_depth + 1):
        for gx, gy in fg:
            extrude.add((gx, gy + d_y))

    solid = fg | extrude
    outline: set[tuple[int, int]] = set()
    for gx, gy in solid:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                outline.add((gx + dx, gy + dy))

    top_hi: set[tuple[int, int]] = {
        (gx, gy) for (gx, gy) in fg if (gx, gy - 1) not in fg
    }

    shadow_d = merge_cells_to_path(outline, ox + unit * 0.45, top_y + unit * 0.72, unit)
    outline_d = merge_cells_to_path(outline, ox, top_y, unit)
    extrude_d = merge_cells_to_path(extrude, ox, top_y, unit)
    fg_d = merge_cells_to_path(fg, ox, top_y, unit)
    hi_d = merge_cells_to_path(top_hi, ox, top_y, unit)

    return (
        f'<g shape-rendering="crispEdges">'
        f'<path fill="#090B1A" opacity=".30" d="{shadow_d}"/>'
        f'<path fill="{outline_color}" d="{outline_d}"/>'
        f'<path fill="{extrude_color}" d="{extrude_d}"/>'
        f'<path fill="{fill_ref}" d="{fg_d}"/>'
        f'<path fill="{highlight_color}" opacity=".50" d="{hi_d}"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# Detailed 16-bit Pixel Landscape & Sprite Builders
# ---------------------------------------------------------------------------

def draw_pixel_cloud(x: int, y: int, scale: float, top_c: str, body_c: str, shade_c: str) -> str:
    grid = [
        "........######............",
        "......##TTTTTT##..........",
        ".....#TTTTTTTTTT#...####..",
        "...##TTTTTTTTTTTT##TTTTT#.",
        "..#TTBBBBBBBBBBBBBBTTTTTT#",
        ".#TTBBBBBBBBBBBBBBBBBBBBB#",
        "#TTBBBBBBBBBBBBBBBBBBBBBB#",
        "#BBBBBBBBBBBBBBBBBBBBBBBB#",
        ".#SSSSSSSSSSSSSSSSSSSSSS#.",
        "..######################..",
    ]
    pal = {"T": top_c, "B": body_c, "S": shade_c, "#": body_c}
    return render_sprite(grid, pal, x, y, 3.8 * scale)


def draw_pixel_mountains(
    peaks: list[tuple[int, int, int]],
    base_y: int,
    step: int,
    body_c: str,
    shade_c: str,
    cap_c: str | None = None,
) -> str:
    """Build jagged pixel-stepped alpine mountain ridges with shaded east slopes and optional snow/moon caps."""
    body_cells: set[tuple[int, int]] = set()
    shade_cells: set[tuple[int, int]] = set()
    cap_cells: set[tuple[int, int]] = set()

    cols = 1080 // step + 2
    base_row = base_y // step
    for gx in range(cols):
        px = gx * step
        best_h = 0.0
        best_peak_x = 0
        best_peak_h = 1
        for peak_x, peak_h, half_w in peaks:
            dist = abs(px - peak_x)
            if dist < half_w:
                h = peak_h * (1.0 - dist / half_w)
                if h > best_h:
                    best_h = h
                    best_peak_x = peak_x
                    best_peak_h = peak_h
        if best_h <= 0:
            continue
        rows = int(best_h // step)
        top_row = base_row - rows
        for gy in range(top_row, base_row + 1):
            body_cells.add((gx, gy))
            # Right slope shadow for crisp alpine volume
            if px > best_peak_x + step:
                shade_cells.add((gx, gy))
            # Crisp snow / moonlight crest cap on upper 26% of tall peaks
            if cap_c and best_peak_h >= 92 and (gy - top_row) <= max(2, int(rows * 0.24)):
                if (gx + gy) % 4 != 0 or (gy - top_row) <= 2:
                    cap_cells.add((gx, gy))

    out = ['<g shape-rendering="crispEdges">']
    out.append(f'<path fill="{body_c}" d="{merge_cells_to_path(body_cells, 0, 0, step)}"/>')
    out.append(f'<path fill="{shade_c}" d="{merge_cells_to_path(shade_cells, 0, 0, step)}"/>')
    if cap_c and cap_cells:
        out.append(f'<path fill="{cap_c}" d="{merge_cells_to_path(cap_cells, 0, 0, step)}"/>')
    out.append("</g>")
    return "".join(out)


def draw_pointed_bg_pine(cx: int, base_y: int, scale: float, color: str, hi_color: str) -> str:
    """Crisp triangular stepped pixel evergreen for natural horizon forest."""
    u = 4 * scale
    cmds_m: list[str] = []
    cmds_h: list[str] = []
    tiers = [(0, 9, 4), (3, 7, 4), (6, 5, 4), (9, 3, 3)]
    for row_off, w_max, h_rows in tiers:
        for r in range(h_rows):
            w = max(1, w_max - r * 2)
            x0 = cx - (w * u) / 2
            y0 = base_y - (row_off + r + 1) * u
            cmds_m.append(f"M{x0:.1f} {y0:.1f}h{w * u:.1f}v{u + 0.5:.1f}h-{w * u:.1f}Z")
            if r >= 1 and w >= 3:
                cmds_h.append(f"M{x0:.1f} {y0:.1f}h{u:.1f}v{u:.1f}h-{u:.1f}Z")
    # Tip + trunk stub
    tip_y = base_y - 13 * u
    cmds_m.append(f"M{cx - u / 2:.1f} {tip_y:.1f}h{u:.1f}v{u * 1.5:.1f}h-{u:.1f}Z")
    cmds_m.append(f"M{cx - u:.1f} {base_y:.1f}h{2 * u:.1f}v{2.5 * u:.1f}h-{2 * u:.1f}Z")
    return (
        f'<path fill="{color}" d="{"".join(cmds_m)}"/>'
        f'<path fill="{hi_color}" opacity=".35" d="{"".join(cmds_h)}"/>'
    )


def draw_hero_pine(
    cx: float,
    base_y: float,
    scale: float,
    dark: str,
    mid: str,
    light: str,
    trunk_d: str,
    trunk_l: str,
    light_side: int = 1,
) -> str:
    """Detailed pixel-art multi-tiered pine tree with bark trunk and directional highlights."""
    u = 5 * scale
    parts: list[str] = []
    tw = 4 * u
    th = 11 * u
    parts.append(
        f'<rect x="{cx - tw / 2:.1f}" y="{base_y - th:.1f}" width="{tw:.1f}" height="{th:.1f}" fill="{trunk_d}"/>'
        f'<rect x="{cx - tw / 2 + (u if light_side > 0 else 0):.1f}" y="{base_y - th:.1f}" '
        f'width="{u * 1.4:.1f}" height="{th:.1f}" fill="{trunk_l}"/>'
    )
    tiers = [
        (base_y - 8 * u, 22, 10),
        (base_y - 16 * u, 19, 10),
        (base_y - 24 * u, 16, 9),
        (base_y - 31 * u, 12, 8),
        (base_y - 37 * u, 8, 7),
    ]
    for ty, max_w, rows in tiers:
        for r in range(rows):
            frac = 1.0 - (r / max(1, rows - 1))
            w_cells = max(2, round(max_w * (0.22 + 0.78 * frac)))
            x0 = cx - (w_cells * u) / 2
            y0 = ty - r * u
            if r == 0:
                parts.append(
                    f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w_cells * u:.1f}" height="{u:.1f}" fill="{dark}"/>'
                )
                for n in range(1, w_cells - 1, 3):
                    parts.append(
                        f'<rect x="{x0 + n * u:.1f}" y="{ty + u:.1f}" width="{u:.1f}" height="{u:.1f}" fill="{dark}"/>'
                    )
            else:
                parts.append(
                    f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w_cells * u:.1f}" height="{u + 0.4:.1f}" fill="{mid}"/>'
                )
                sh_w = max(1, w_cells // 3)
                sh_x = x0 if light_side > 0 else x0 + (w_cells - sh_w) * u
                parts.append(
                    f'<rect x="{sh_x:.1f}" y="{y0:.1f}" width="{sh_w * u:.1f}" height="{u + 0.4:.1f}" fill="{dark}"/>'
                )
                hi_w = max(1, w_cells // 4)
                hi_x = x0 + (w_cells - hi_w) * u if light_side > 0 else x0
                if r >= 2:
                    parts.append(
                        f'<rect x="{hi_x:.1f}" y="{y0:.1f}" width="{hi_w * u:.1f}" height="{u:.1f}" fill="{light}"/>'
                    )
    apex_y = base_y - 44 * u
    parts.append(
        f'<rect x="{cx - u / 2:.1f}" y="{apex_y:.1f}" width="{u:.1f}" height="{2 * u:.1f}" fill="{light}"/>'
    )
    return f'<g shape-rendering="crispEdges">{"".join(parts)}</g>'


def draw_pixel_bush(cx: float, cy: float, dark: str, mid: str, light: str) -> str:
    grid = [
        "....OOOOOO......OOOO....",
        "..OOMLLLLMO...OOMLLMO...",
        ".OMLLMMMMMMO.OMLMMMMMO..",
        "OMMMMMMMMMMMOMMMMMMMMMO.",
        "ODDDDDDDDDDDDDDDDDDDDDO.",
        ".OOOOOOOOOOOOOOOOOOOOO..",
    ]
    pal = {"O": dark, "D": dark, "M": mid, "L": light}
    return f'<g shape-rendering="crispEdges">{render_sprite(grid, pal, cx, cy, 4.0)}</g>'


def draw_mossy_log(ox: float, oy: float, is_night: bool) -> str:
    """Horizontal pixel camp log with mossy top, wood end-grain rings, and cute mushrooms."""
    grid = [
        ".....gggggg..........ggggg............gggg..........",
        "...ggGGGGGGg.......ggGGGGGg.........ggGGGGg.........",
        "..OOOOOOOOOOObbbbbbOOOOOOOObbbbbbbbbOOOOOOObbbbbb...",
        ".OeeLLeeeeeeOBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBO..",
        "OeeLLddLLeeeeOBBBBBbbBBBBBBBBBbbBBBBBBBBbbBBBBBBBBO.",
        "OeLddDDddLeeeOBBBBbbbbBBBBBBBbbbbBBBBBBbbbbBBBBBBBO.",
        "OeLdDddDdLeeeODDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDO.",
        "OeLddDDddLeeeODDDddDDDDDDddDDDDDDDDddDDDDDDDddDDDDO.",
        "OeeLLddLLeeeeODDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDO.",
        ".OeeLLeeeeeeOkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkO..",
        "..OOOOOOOOOOOkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk...",
        "....OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO....",
    ]
    if is_night:
        pal = {
            "O": "#23120B",
            "B": "#7B4527",
            "b": "#A45F35",
            "D": "#522A16",
            "d": "#3D1E10",
            "k": "#361B0F",
            "e": "#A57147",
            "L": "#CC9966",
            "g": "#1E513A",
            "G": "#367A52",
        }
    else:
        pal = {
            "O": "#3A1E11",
            "B": "#8D522D",
            "b": "#B06E3E",
            "D": "#693A1E",
            "d": "#4F2A15",
            "k": "#4A2714",
            "e": "#C99660",
            "L": "#E5BC86",
            "g": "#2D7A43",
            "G": "#56B05A",
        }
    shroom = [
        "..OOOO..",
        ".ORwRRO.",
        "ORRRRwRO",
        "OOOOOOOO",
        "..OSSO..",
        "..OSSO..",
    ]
    spal = {
        "O": "#2A150E",
        "R": "#DC2626" if not is_night else "#B91C1C",
        "w": "#FFFBEB",
        "S": "#F5E6CA" if not is_night else "#C9B99B",
    }
    return (
        f'<g shape-rendering="crispEdges">'
        # Ground shadow beneath log
        f'<rect x="{ox + 12:.1f}" y="{oy + 48:.1f}" width="212" height="10" rx="4" fill="#091318" opacity=".32"/>'
        f'{render_sprite(grid, pal, ox, oy, 4.5)}'
        f'{render_sprite(shroom, spal, ox - 16, oy + 32, 3.6)}'
        f"</g>"
    )


def draw_crab_and_laptop(ox: float, oy: float, is_night: bool) -> str:
    """Adorable animated Ferris-style orange crab wearing a cozy scarf, typing on a laptop."""
    u = 4.2
    crab_body = [
        "......OO....OO....OO......",
        ".....OHOOOOOHOOOOOHO......",
        "....OHHHHHHMMMMMMHHHO.....",
        "...OHHHHHMMMMMMMMMMMHO....",
        "..OHHHMMMMMMMMMMMMMMMHO...",
        "..OHHMMMMMMMMMMMMMMMMMO...",
        "..OHMMMMMMMMMMMMMMMMMMO...",
        "..OMMPPMMMMMMMMMMMMPPMO...",
        "..ODMMMMMMMMMMMMMMMMDDO...",
        "...OOSSSSSSSSSSSSSSSOO....",
        "..OOOSRSSRSSRSSRSSROOO....",
        "...OORSSRSSRSSRSSRRRO.....",
        "....OODDDDDDDDDDDDO.......",
        "...OO.OO..OO..OO.OO.......",
        "..OO..OO..OO..OO..OO......",
    ]
    # Animated fluttering scarf tail hanging gently off the left side!
    scarf_tail = [
        ".OO..",
        "OSRO.",
        "ORSO.",
        ".OSO.",
        "..OO.",
    ]
    if is_night:
        pal = {
            "O": "#2B110A",
            "H": "#FFB56E",
            "M": "#F2642A",
            "D": "#BF3E16",
            "P": "#FF97A8",
            "S": "#DC2626",
            "R": "#FDE68A",
        }
    else:
        pal = {
            "O": "#3A170D",
            "H": "#FFBC70",
            "M": "#F5692C",
            "D": "#C84217",
            "P": "#FF9EB5",
            "S": "#E11D48",
            "R": "#FEF08A",
        }

    eyes_open = [
        "........OO........OO......",
        ".......OWKO......OWKO.....",
        ".......OKKO......OKKO.....",
        "........OO........OO......",
    ]
    eye_pal = {"O": "#1C0D08", "K": "#1A1220", "W": "#FFFFFF"}

    # Typing pincer claws reaching onto the laptop keyboard (properly wrapped in outer translate!)
    claw_sprite = [
        "..OOO..",
        ".OHHHO.",
        "OHMMMO.",
        "OMMMO..",
        ".OOO...",
    ]

    # Silver pixel laptop resting flush on the mossy log right beside the crab
    laptop_x = ox + 104
    laptop_y = oy + 25
    laptop_grid = [
        "........OOOOOOOOOOOO.",
        ".......OLLLLLLLLLLLLO",
        "......OLLLLSSLLLLLLLO",
        ".....OLLLLSSSSLLLLLLO",
        "....OLLLLLLSSLLLLLLLO",
        "...OLLLLLLLLLLLLLLLLO",
        "..OLLLLLLLLLLLLLLLLL.",
        ".OCCCCCCCCCCCCCCCCOO.",
        "ODDDDDDDDDDDDDDDDDDDO",
        ".OOOOOOOOOOOOOOOOOOO.",
    ]
    lap_pal = {
        "O": "#1E293B",
        "L": "#CBD5E1" if not is_night else "#94A3B8",
        "S": "#FFFFFF" if not is_night else "#E0F2FE",
        "C": "#38BDF8" if is_night else "#7DD3FC",
        "D": "#64748B" if not is_night else "#475569",
    }

    # Soft cyan-blue screen glow spilling onto crab's face & claws at night
    screen_glow = (
        f'<ellipse class="screen-glow" cx="{ox + 108:.1f}" cy="{oy + 38:.1f}" '
        f'rx="54" ry="30" fill="url(#laptopGlow)"/>'
        if is_night
        else ""
    )

    # Cozy steaming coffee mug resting solidly on the left edge of the mossy log!
    mug_x = ox - 44
    mug_y = oy + 36
    mug_grid = [
        ".OOOOOO...",
        "OWWWWWWO..",
        "OWMMMMWOO.",
        "OWMMMMW.WO",
        "OWMMMMWOO.",
        "OWDDDDWO..",
        ".OOOOOO...",
    ]
    mug_pal = {
        "O": "#2E1A12",
        "W": "#FFFBEB" if not is_night else "#E8DBC5",
        "M": "#F5E6D3" if not is_night else "#C9B79C",
        "D": "#D6BFA3" if not is_night else "#9E8B73",
    }

    # Properly wrapped outer translate + inner animated steam!
    steam = (
        f'<g transform="translate({mug_x + 9:.1f} {mug_y - 2:.1f})">'
        f'<g class="steam1">'
        f'<rect x="0" y="-6" width="4" height="4" fill="#FFFFFF" opacity=".72"/>'
        f'<rect x="4" y="-12" width="4" height="5" fill="#FFFFFF" opacity=".50"/>'
        f"</g></g>"
        f'<g transform="translate({mug_x + 17:.1f} {mug_y:.1f})">'
        f'<g class="steam2">'
        f'<rect x="0" y="-5" width="4" height="4" fill="#FFFFFF" opacity=".62"/>'
        f'<rect x="-3" y="-11" width="4" height="5" fill="#FFFFFF" opacity=".42"/>'
        f"</g></g>"
    )

    return (
        f'<g shape-rendering="crispEdges">'
        f"{screen_glow}"
        # Crab bobbing gently while coding
        f'<g transform="translate({ox:.1f} {oy:.1f})">'
        f'<g class="crab-bob">'
        # Fluttering scarf tail visibly trailing off the crab's left shoulder
        f'<g transform="translate({-0.6 * u:.1f} {10.2 * u:.1f})">'
        f'<g class="sway">{render_sprite(scarf_tail, pal, 0, 0, u * 0.92)}</g></g>'
        # Crab body & eyes
        f"{render_sprite(crab_body, pal, 0, 0, u)}"
        f'<g class="crab-blink">{render_sprite(eyes_open, eye_pal, 0, 3 * u, u)}</g>'
        # Properly wrapped animated typing pincer claws tapping the laptop keyboard!
        f'<g transform="translate({22.2 * u:.1f} {9.8 * u:.1f})">'
        f'<g class="claw-l">{render_sprite(claw_sprite, pal, 0, 0, u * 0.85)}</g></g>'
        f'<g transform="translate({25.4 * u:.1f} {10.5 * u:.1f})">'
        f'<g class="claw-r">{render_sprite(claw_sprite, pal, 0, 0, u * 0.85)}</g></g>'
        f"</g></g>"
        # Laptop resting solidly on the log
        f"{render_sprite(laptop_grid, lap_pal, laptop_x, laptop_y, 3.8)}"
        # Coffee mug resting solidly on the log + animated curling steam
        f"{render_sprite(mug_grid, mug_pal, mug_x, mug_y, 3.8)}"
        f"{steam}"
        f"</g>"
    )


def draw_camp_tent(ox: float, oy: float, is_night: bool) -> str:
    """Cozy 16-bit pixel A-frame canvas tent with open flap, glowing lantern, sleeping pad, and firewood."""
    canvas_hi = "#F5E4C3" if not is_night else "#D2B78E"
    canvas_mid = "#DEC192" if not is_night else "#A58963"
    canvas_sh = "#B89564" if not is_night else "#765E42"
    pole = "#5C361D" if not is_night else "#3B2214"
    outline = "#2C180E" if not is_night else "#170F16"
    inside = "#2F1D17" if not is_night else "#211417"
    glow_in = "#F59E0B" if not is_night else "#FFB74D"

    parts: list[str] = ['<g shape-rendering="crispEdges">']
    # Soft ground contact shadow under tent
    parts.append(
        f'<ellipse cx="{ox + 124:.1f}" cy="{oy + 138:.1f}" rx="124" ry="12" fill="#091318" opacity=".32"/>'
    )
    # Guy ropes & pegs
    parts.append(
        f'<line x1="{ox + 58:.1f}" y1="{oy + 10:.1f}" x2="{ox - 20:.1f}" y2="{oy + 132:.1f}" '
        f'stroke="{outline}" stroke-width="2.5" opacity=".7"/>'
        f'<line x1="{ox + 170:.1f}" y1="{oy + 16:.1f}" x2="{ox + 244:.1f}" y2="{oy + 134:.1f}" '
        f'stroke="{outline}" stroke-width="2.5" opacity=".7"/>'
        f'<rect x="{ox - 24:.1f}" y="{oy + 128:.1f}" width="6" height="10" fill="{pole}"/>'
        f'<rect x="{ox + 241:.1f}" y="{oy + 130:.1f}" width="6" height="10" fill="{pole}"/>'
    )

    # Tent right canvas wall
    parts.append(
        f'<polygon points="{ox + 68:.1f},{oy + 6:.1f} {ox + 180:.1f},{oy + 14:.1f} '
        f'{ox + 228:.1f},{oy + 132:.1f} {ox + 122:.1f},{oy + 138:.1f}" '
        f'fill="{canvas_mid}" stroke="{outline}" stroke-width="4" stroke-linejoin="round"/>'
    )
    # Sunlit / firelit highlight fold + shaded back fold
    parts.append(
        f'<polygon points="{ox + 72:.1f},{oy + 10:.1f} {ox + 114:.1f},{oy + 13:.1f} '
        f'{ox + 154:.1f},{oy + 134:.1f} {ox + 122:.1f},{oy + 136:.1f}" fill="{canvas_hi}"/>'
        f'<polygon points="{ox + 162:.1f},{oy + 16:.1f} {ox + 178:.1f},{oy + 17:.1f} '
        f'{ox + 225:.1f},{oy + 130:.1f} {ox + 206:.1f},{oy + 131:.1f}" fill="{canvas_sh}"/>'
    )
    for sy in (44, 82, 114):
        parts.append(
            f'<rect x="{ox + 126 + (sy - 44) * 0.25:.1f}" y="{oy + sy:.1f}" '
            f'width="66" height="3" fill="{canvas_sh}" opacity=".50"/>'
        )

    # Front triangular entrance opening
    parts.append(
        f'<polygon points="{ox + 68:.1f},{oy + 6:.1f} {ox + 124:.1f},{oy + 138:.1f} '
        f'{ox + 6:.1f},{oy + 134:.1f}" fill="{inside}" stroke="{outline}" stroke-width="4" stroke-linejoin="round"/>'
    )
    # Warm lantern light spilling inside the tent interior
    parts.append(
        f'<polygon class="lantern-glow" points="{ox + 68:.1f},{oy + 16:.1f} {ox + 118:.1f},{oy + 134:.1f} '
        f'{ox + 14:.1f},{oy + 131:.1f}" fill="url(#tentGlow)"/>'
    )

    # Cozy sleeping bag & pillow inside tent floor
    parts.append(
        f'<rect x="{ox + 24:.1f}" y="{oy + 112:.1f}" width="78" height="20" rx="2" fill="#B45309" stroke="{outline}" stroke-width="2.5"/>'
        f'<rect x="{ox + 30:.1f}" y="{oy + 115:.1f}" width="50" height="14" fill="#DC2626"/>'
        f'<rect x="{ox + 36:.1f}" y="{oy + 118:.1f}" width="38" height="5" fill="#FDE68A" opacity=".78"/>'
        f'<rect x="{ox + 78:.1f}" y="{oy + 106:.1f}" width="22" height="13" rx="2" fill="#FEF3C7" stroke="{outline}" stroke-width="2.5"/>'
    )

    # Folded-back left & right canvas flaps framing doorway
    parts.append(
        f'<polygon points="{ox + 68:.1f},{oy + 6:.1f} {ox + 28:.1f},{oy + 134:.1f} '
        f'{ox + 2:.1f},{oy + 132:.1f}" fill="{canvas_hi}" stroke="{outline}" stroke-width="3.5" stroke-linejoin="round"/>'
        f'<polygon points="{ox + 68:.1f},{oy + 6:.1f} {ox + 128:.1f},{oy + 138:.1f} '
        f'{ox + 104:.1f},{oy + 136:.1f}" fill="{canvas_sh}" stroke="{outline}" stroke-width="3.5" stroke-linejoin="round"/>'
    )

    # Crossed wooden tent apex poles
    parts.append(
        f'<line x1="{ox + 60:.1f}" y1="{oy - 6:.1f}" x2="{ox + 76:.1f}" y2="{oy + 14:.1f}" stroke="{pole}" stroke-width="5"/>'
        f'<line x1="{ox + 76:.1f}" y1="{oy - 6:.1f}" x2="{ox + 60:.1f}" y2="{oy + 14:.1f}" stroke="{pole}" stroke-width="5"/>'
    )

    # Gently swaying hanging pixel camp lantern inside the tent apex!
    lx, ly = ox + 68, oy + 24
    parts.append(
        f'<g transform="translate({lx:.1f} {ly:.1f})">'
        f'<g class="lantern-sway">'
        f'<rect x="-1.5" y="0" width="3" height="14" fill="{outline}"/>'
        f'<rect x="-7" y="13" width="14" height="4" fill="#475569"/>'
        f'<rect x="-6" y="17" width="12" height="14" fill="{glow_in}" stroke="{outline}" stroke-width="2"/>'
        f'<rect x="-3" y="20" width="6" height="8" fill="#FFFBEB"/>'
        f'<rect x="-7" y="31" width="14" height="4" fill="#475569"/>'
        f"</g></g>"
    )

    # Stacked firewood pile next to right side of tent
    logs_x = ox + 198
    logs_y = oy + 114
    for dx, dy in [(0, 12), (14, 12), (28, 12), (7, 2), (21, 2), (14, -8)]:
        parts.append(
            f'<rect x="{logs_x + dx:.1f}" y="{logs_y + dy:.1f}" width="15" height="11" fill="#5C3118" stroke="{outline}" stroke-width="2"/>'
            f'<rect x="{logs_x + dx + 3:.1f}" y="{logs_y + dy + 2:.1f}" width="9" height="7" fill="#C99660"/>'
            f'<rect x="{logs_x + dx + 6:.1f}" y="{logs_y + dy + 4:.1f}" width="3" height="3" fill="#7C4624"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def draw_center_campfire(cx: float, cy: float, is_night: bool) -> str:
    """Hero animated 16-bit campfire with stone ring, logs, dual-phase flickering flames, embers, and smoke."""
    parts: list[str] = []

    halo_rx = 190 if is_night else 118
    halo_ry = 70 if is_night else 42
    parts.append(
        f'<ellipse class="fire-halo" cx="{cx:.1f}" cy="{cy + 4:.1f}" '
        f'rx="{halo_rx}" ry="{halo_ry}" fill="url(#groundFireGlow)"/>'
    )
    parts.append(
        f'<circle class="fire-halo" cx="{cx:.1f}" cy="{cy - 34:.1f}" '
        f'r="{132 if is_night else 82}" fill="url(#airFireGlow)"/>'
    )

    parts.append(f'<g transform="translate({cx:.1f} {cy:.1f})" shape-rendering="crispEdges">')

    # Back stones of firepit ring
    for sx, sy, sw, sh, dk, lt in [
        (-44, -10, 17, 11, "#475569", "#94A3B8"),
        (-25, -14, 19, 11, "#64748B", "#CBD5E1"),
        (-3, -15, 19, 11, "#475569", "#94A3B8"),
        (19, -13, 19, 11, "#64748B", "#CBD5E1"),
        (35, -8, 16, 11, "#475569", "#94A3B8"),
    ]:
        parts.append(
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{dk}" stroke="#1E293B" stroke-width="2"/>'
            f'<rect x="{sx + 2}" y="{sy + 1}" width="{sw - 5}" height="3" fill="{lt}"/>'
        )

    # Ash bed & crossed firewood logs
    parts.append(
        '<ellipse cx="0" cy="-2" rx="35" ry="9" fill="#1C1917"/>'
        '<rect x="-33" y="-12" width="66" height="10" fill="#5C2D16" stroke="#241108" stroke-width="2"/>'
        '<rect x="-27" y="-16" width="54" height="8" fill="#7C3F1E" stroke="#241108" stroke-width="2"/>'
        '<rect x="-18" y="-15" width="36" height="4" fill="#EA580C" opacity=".82"/>'
    )

    # Soft curling smoke puffs rising above flame
    smoke_col = "#F1F5F9" if not is_night else "#94A3B8"
    smoke_op = ".48" if not is_night else ".22"
    for smx, smy, smw, dly in [(-9, -76, 16, -0.3), (7, -88, 14, -1.7), (-3, -98, 18, -3.0)]:
        parts.append(
            f'<g class="smoke" style="animation-delay:{dly:.1f}s">'
            f'<rect x="{smx}" y="{smy}" width="{smw}" height="9" fill="{smoke_col}" opacity="{smoke_op}"/>'
            f'<rect x="{smx + 3}" y="{smy - 5}" width="{smw - 6}" height="6" fill="{smoke_col}" opacity="{smoke_op}"/>'
            f"</g>"
        )

    # Outer & inner dual-phase flickering 16-bit pixel flame!
    parts.append(
        '<g transform="translate(0 -12)">'
        '<g class="hero-flame">'
        '<path fill="#DC2626" d="M-28 0v-15h-4v-15h7v-11h5v8h4v-18h5v-11h5v-10h6v12h5v11h5v-8h5v13h5v13h-4v15h-3v16Z"/>'
        '<path fill="#F97316" d="M-22 0v-14h-3v-11h6v-12h5v-12h6v-10h5v12h5v13h5v-6h4v15h-4v15Z"/>'
        "</g>"
        '<g class="inner-flame">'
        '<path fill="#FACC15" d="M-15 0v-12h2v-13h5v-13h6v-9h4v11h5v13h3v23Z"/>'
        '<path fill="#FFFBEB" d="M-8 0v-12h4v-11h6v11h4v12Z"/>'
        "</g></g>"
    )

    # Foreground stones of ring with firelight rim reflection
    for sx, sy, sw, sh, dk, lt in [
        (-48, -1, 18, 13, "#475569", "#94A3B8"),
        (-29, 3, 21, 14, "#64748B", "#CBD5E1"),
        (-6, 5, 21, 14, "#475569", "#94A3B8"),
        (17, 3, 21, 14, "#64748B", "#CBD5E1"),
        (37, -1, 17, 13, "#475569", "#94A3B8"),
    ]:
        parts.append(
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{dk}" stroke="#1E293B" stroke-width="2"/>'
            f'<rect x="{sx + 2}" y="{sy + 2}" width="{sw - 5}" height="3" fill="{lt}"/>'
            f'<rect x="{sx + 3}" y="{sy + 1}" width="{sw - 7}" height="2" fill="#FDBA74" opacity=".62"/>'
        )

    # Rising glowing embers
    for ex, ey, esz, ecol, dly in [
        (-18, -74, 5, "#FDE047", -0.2),
        (13, -68, 4, "#FB923C", -1.0),
        (-4, -86, 5, "#FEF08A", -1.8),
        (22, -80, 4, "#FDE047", -2.5),
        (-24, -60, 4, "#F97316", -0.7),
        (6, -74, 4, "#FFFBEB", -2.1),
    ]:
        parts.append(
            f'<g class="ember-rise" style="animation-delay:{dly:.1f}s">'
            f'<rect x="{ex}" y="{ey}" width="{esz}" height="{esz}" fill="{ecol}"/>'
            f"</g>"
        )

    parts.append("</g>")
    return "".join(parts)


def draw_fern(x: float, y: float, flip: int, col_d: str, col_l: str, delay: float) -> str:
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({flip} 1)">'
        f'<g class="sway" style="animation-delay:{delay:.1f}s" shape-rendering="crispEdges">'
        f'<path fill="{col_d}" d="M0 0v-6h6v-6h9v-6h11v-6h9v6h-7v6h-9v6h-9v6Z"/>'
        f'<path fill="{col_l}" d="M4 -6h7v-5h9v-5h11v-4h6v4h-8v5h-9v5Z"/>'
        f'<path fill="{col_d}" d="M-4 0v-9h-9v-6h-10v-5h-7v5h9v6h9v9Z"/>'
        f"</g></g>"
    )


def build_banner(mode: str) -> str:
    is_night = mode == "night"
    rng = Random(2026 if is_night else 2025)

    if is_night:
        sky_stops = [
            ("0%", "#090D22"),
            ("40%", "#151D44"),
            ("76%", "#242A5B"),
            ("100%", "#3B3768"),
        ]
        mtn_far = ("#1F2A56", "#161E42", "#47558B")
        mtn_mid = ("#172245", "#111A36", None)
        bg_pine = ("#101D36", "#1E3A5F")
        fg_pine = ("#0D1E29", "#183442", "#2D5566", "#2A1812", "#472A1E")
        bush_c = ("#0D2426", "#183D3B", "#2C6356")
        meadow_hi = "#1F423E"
        meadow_mid = "#153033"
        meadow_dk = "#0E2127"
        dirt_c = "#2F2426"
        dirt_hi = "#3D2D2B"
        title_grad = ("#FFFDF0", "#FFE27A", "#F59E0B")
        title_outline = "#140F29"
        title_extrude = "#B45309"
        sub_grad = ("#FFFFFF", "#E0E7FF", "#C7D2FE")
        sub_outline = "#12102B"
        sub_extrude = "#4338CA"
        fern_c = ("#11322F", "#24584C")
    else:
        sky_stops = [
            ("0%", "#4AAAE8"),
            ("44%", "#82CEFA"),
            ("78%", "#C5EBFF"),
            ("100%", "#FFF1C9"),
        ]
        mtn_far = ("#8FBDD9", "#75A5C6", "#F8FAFC")
        mtn_mid = ("#6197B5", "#4D7E9B", None)
        bg_pine = ("#2E664E", "#4D8E68")
        fg_pine = ("#1C4834", "#2D6E46", "#56A35C", "#4A2A17", "#734424")
        bush_c = ("#1F5230", "#357D44", "#5DB35D")
        meadow_hi = "#64B057"
        meadow_mid = "#478D48"
        meadow_dk = "#2D653A"
        dirt_c = "#B48652"
        dirt_hi = "#C99A63"
        title_grad = ("#FFFDF2", "#FFE26A", "#F59E0B")
        title_outline = "#3A1C0E"
        title_extrude = "#B45309"
        sub_grad = ("#FFFFFF", "#FFFBEB", "#FDE68A")
        sub_outline = "#2F190D"
        sub_extrude = "#78350F"
        fern_c = ("#245B34", "#4A964C")

    defs = f"""
<defs>
  <clipPath id="bannerFrame"><rect width="1080" height="540" rx="24"/></clipPath>
  <linearGradient id="skyGrad" x2="0" y2="1">
    {"".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in sky_stops)}
  </linearGradient>
  <linearGradient id="auroraGrad" x1="0" y1="0" x2="1" y2="0.4">
    <stop offset="0%" stop-color="#34D399" stop-opacity="0"/>
    <stop offset="26%" stop-color="#34D399" stop-opacity=".28"/>
    <stop offset="54%" stop-color="#38BDF8" stop-opacity=".24"/>
    <stop offset="80%" stop-color="#A78BFA" stop-opacity=".26"/>
    <stop offset="100%" stop-color="#A78BFA" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="titleGrad" x2="0" y2="1">
    <stop offset="0%" stop-color="{title_grad[0]}"/>
    <stop offset="52%" stop-color="{title_grad[1]}"/>
    <stop offset="100%" stop-color="{title_grad[2]}"/>
  </linearGradient>
  <linearGradient id="subGrad" x2="0" y2="1">
    <stop offset="0%" stop-color="{sub_grad[0]}"/>
    <stop offset="60%" stop-color="{sub_grad[1]}"/>
    <stop offset="100%" stop-color="{sub_grad[2]}"/>
  </linearGradient>
  <linearGradient id="sunRay" x1="0" y1="0" x2="0.45" y2="1">
    <stop offset="0%" stop-color="#FFFBEB" stop-opacity=".26"/>
    <stop offset="100%" stop-color="#FFFBEB" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="sunHalo">
    <stop offset="0%" stop-color="#FFF9C4" stop-opacity=".82"/>
    <stop offset="45%" stop-color="#FDE047" stop-opacity=".30"/>
    <stop offset="100%" stop-color="#FDE047" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="moonHalo">
    <stop offset="0%" stop-color="#FFF7CC" stop-opacity=".46"/>
    <stop offset="55%" stop-color="#C7D2FE" stop-opacity=".16"/>
    <stop offset="100%" stop-color="#C7D2FE" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="groundFireGlow">
    <stop offset="0%" stop-color="#FFAE34" stop-opacity="{'.56' if is_night else '.30'}"/>
    <stop offset="56%" stop-color="#F97316" stop-opacity="{'.24' if is_night else '.10'}"/>
    <stop offset="100%" stop-color="#F97316" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="airFireGlow">
    <stop offset="0%" stop-color="#FDE047" stop-opacity="{'.38' if is_night else '.18'}"/>
    <stop offset="55%" stop-color="#FF7828" stop-opacity="{'.18' if is_night else '.06'}"/>
    <stop offset="100%" stop-color="#FF7828" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="tentGlow" cx="50%" cy="35%" r="65%">
    <stop offset="0%" stop-color="#FFE082" stop-opacity="{'.76' if is_night else '.40'}"/>
    <stop offset="60%" stop-color="#FF8F00" stop-opacity="{'.32' if is_night else '.14'}"/>
    <stop offset="100%" stop-color="#FF8F00" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="laptopGlow">
    <stop offset="0%" stop-color="#7DD3FC" stop-opacity=".50"/>
    <stop offset="58%" stop-color="#38BDF8" stop-opacity=".18"/>
    <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="flyGlow">
    <stop offset="0%" stop-color="#FEF08A" stop-opacity=".92"/>
    <stop offset="100%" stop-color="#FACC15" stop-opacity="0"/>
  </radialGradient>
  <g id="sparkle4">
    <path fill="#FFFBEB" d="M-2-8h4v6h6v4h-6v6h-4v-6h-6v-4h6Z"/>
  </g>
  <g id="firefly">
    <circle r="11" fill="url(#flyGlow)"/>
    <rect x="-2" y="-2" width="4" height="4" fill="#FFFDF0"/>
  </g>
  <style>
    @keyframes cloudSlow {{
      0% {{ transform: translateX(-160px); }}
      100% {{ transform: translateX(1240px); }}
    }}
    @keyframes auroraWave {{
      0%, 100% {{ transform: translateX(-24px) scaleY(1); opacity: .72; }}
      50% {{ transform: translateX(24px) scaleY(1.12); opacity: 1; }}
    }}
    @keyframes heroFlicker {{
      0%, 100% {{ transform: scale(1, 1); }}
      28% {{ transform: scale(0.94, 1.09); }}
      58% {{ transform: scale(1.05, 0.93); }}
      82% {{ transform: scale(0.97, 1.06); }}
    }}
    @keyframes innerFlicker {{
      0%, 100% {{ transform: scale(1.03, 0.96); }}
      40% {{ transform: scale(0.94, 1.10); }}
      75% {{ transform: scale(1.04, 0.98); }}
    }}
    @keyframes haloPulse {{
      0%, 100% {{ opacity: .84; transform: scale(1); }}
      50% {{ opacity: 1; transform: scale(1.05); }}
    }}
    @keyframes emberUp {{
      0% {{ transform: translate(0px, 0px); opacity: .98; }}
      55% {{ transform: translate(7px, -38px); opacity: .85; }}
      100% {{ transform: translate(-5px, -78px); opacity: 0; }}
    }}
    @keyframes smokeUp {{
      0% {{ transform: translate(0px, 0px) scale(.85); opacity: 0; }}
      22% {{ opacity: .85; }}
      100% {{ transform: translate(16px, -58px) scale(1.35); opacity: 0; }}
    }}
    @keyframes crabBob {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-2.5px); }}
    }}
    @keyframes blink {{
      0%, 44%, 49%, 100% {{ opacity: 1; }}
      46.5% {{ opacity: 0; }}
    }}
    @keyframes tapL {{
      0%, 100% {{ transform: translateY(0px); }}
      35% {{ transform: translateY(-4px); }}
      65% {{ transform: translateY(1px); }}
    }}
    @keyframes tapR {{
      0%, 100% {{ transform: translateY(-3px); }}
      40% {{ transform: translateY(1.5px); }}
      75% {{ transform: translateY(-4px); }}
    }}
    @keyframes steamFloat {{
      0% {{ transform: translateY(0px); opacity: 0; }}
      30% {{ opacity: .85; }}
      100% {{ transform: translateY(-18px); opacity: 0; }}
    }}
    @keyframes lanternSway {{
      0%, 100% {{ transform: rotate(-4deg); }}
      50% {{ transform: rotate(4deg); }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: .20; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes shoot {{
      0%, 78% {{ transform: translate(0px, 0px); opacity: 0; }}
      82% {{ opacity: 1; }}
      94% {{ transform: translate(230px, 95px); opacity: 0; }}
      100% {{ transform: translate(230px, 95px); opacity: 0; }}
    }}
    @keyframes flyDrift {{
      0%, 100% {{ transform: translate(0px, 0px); opacity: .28; }}
      50% {{ transform: translate(11px, -17px); opacity: 1; }}
    }}
    @keyframes sway {{
      0%, 100% {{ transform: rotate(-2.5deg); }}
      50% {{ transform: rotate(2.5deg); }}
    }}
    @keyframes birdGlide {{
      0% {{ transform: translate(-60px, 0px); opacity: 0; }}
      10% {{ opacity: .85; }}
      50% {{ transform: translate(160px, -16px); opacity: .85; }}
      90% {{ opacity: .85; }}
      100% {{ transform: translate(380px, -6px); opacity: 0; }}
    }}
    @keyframes rayPulse {{
      0%, 100% {{ opacity: .68; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes titleFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-3px); }}
    }}
    .cloud-a {{ animation: cloudSlow 48s linear infinite; }}
    .cloud-b {{ animation: cloudSlow 66s linear infinite; }}
    .cloud-c {{ animation: cloudSlow 56s linear infinite; }}
    .aurora {{ animation: auroraWave 11s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .hero-flame {{ animation: heroFlicker 1.35s ease-in-out infinite; }}
    .inner-flame {{ animation: innerFlicker 1.05s ease-in-out infinite; }}
    .fire-halo {{ animation: haloPulse 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .ember-rise {{ animation: emberUp 3.0s ease-out infinite; }}
    .smoke {{ animation: smokeUp 4.2s ease-out infinite; }}
    .crab-bob {{ animation: crabBob 2.4s ease-in-out infinite; }}
    .crab-blink {{ animation: blink 4.8s steps(1, end) infinite; }}
    .claw-l {{ animation: tapL 0.68s ease-in-out infinite; }}
    .claw-r {{ animation: tapR 0.68s ease-in-out infinite; }}
    .steam1 {{ animation: steamFloat 2.8s ease-out infinite; }}
    .steam2 {{ animation: steamFloat 2.8s ease-out infinite; animation-delay: -1.4s; }}
    .lantern-sway {{ animation: lanternSway 3.8s ease-in-out infinite; }}
    .lantern-glow {{ animation: rayPulse 2.6s ease-in-out infinite; }}
    .screen-glow {{ animation: rayPulse 3.2s ease-in-out infinite; }}
    .tw {{ animation: twinkle 2.8s ease-in-out infinite; }}
    .shoot1 {{ animation: shoot 8.5s ease-in infinite; }}
    .shoot2 {{ animation: shoot 12.2s ease-in infinite; animation-delay: -5.4s; }}
    .fly {{ animation: flyDrift 5.2s ease-in-out infinite; }}
    .sway {{ animation: sway 4.2s ease-in-out infinite; }}
    .bird {{ animation: birdGlide 22s linear infinite; }}
    .ray {{ animation: rayPulse 5.4s ease-in-out infinite; }}
    .title-group {{ animation: titleFloat 4.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
</defs>
"""

    scene: list[str] = [f'<rect width="1080" height="540" fill="url(#skyGrad)"/>']

    # --- SKY DETAILS ---
    if is_night:
        # Soft magical twilight aurora ribbon undulating across upper sky!
        scene.append(
            '<path class="aurora" fill="url(#auroraGrad)" d="'
            "M40 165 Q240 65 470 120 T920 75 Q1010 58 1060 95 "
            "L1060 155 Q900 135 670 175 T180 185 Q100 198 40 165 Z"
            '"/>'
        )
        # Twinkling Starfield
        for idx in range(76):
            sx = rng.randrange(18, 1062)
            sy = rng.randrange(14, 276)
            sz = rng.choice([2, 3, 3, 4])
            col = "#FFF7CC" if idx % 3 == 0 else "#C7D2FE"
            cls = ' class="tw"' if idx % 2 == 0 else ""
            dly = f' style="animation-delay:-{(idx * 0.43) % 2.8:.1f}s"' if cls else ""
            scene.append(
                f'<rect{cls}{dly} x="{sx}" y="{sy}" width="{sz}" height="{sz}" fill="{col}" opacity=".84"/>'
            )
        # Twinkling 4-point pixel stars (clear of title)
        for sx, sy, sc, dly in [
            (256, 46, 0.8, -0.4),
            (858, 56, 0.9, -1.5),
            (954, 118, 0.7, -2.1),
            (94, 134, 0.65, -0.9),
            (684, 34, 0.72, -1.9),
        ]:
            scene.append(
                f'<g transform="translate({sx} {sy}) scale({sc})">'
                f'<g class="tw" style="animation-delay:{dly:.1f}s"><use href="#sparkle4"/></g></g>'
            )
        # Shooting stars
        scene.append(
            '<g class="shoot1">'
            '<line x1="230" y1="26" x2="294" y2="52" stroke="#FFFBEB" stroke-width="3" stroke-linecap="round" opacity=".88"/>'
            '<rect x="292" y="50" width="5" height="5" fill="#FFFBEB"/>'
            "</g>"
            '<g class="shoot2">'
            '<line x1="690" y1="20" x2="748" y2="44" stroke="#E0E7FF" stroke-width="2.5" stroke-linecap="round" opacity=".82"/>'
            '<rect x="746" y="42" width="4" height="4" fill="#FFFBEB"/>'
            "</g>"
        )
        # Glowing Pixel Crescent Moon positioned cleanly left of title!
        scene.append(
            '<circle class="ray" cx="152" cy="76" r="62" fill="url(#moonHalo)"/>'
            '<g transform="translate(128 48) scale(2.5)" shape-rendering="crispEdges">'
            '<path fill="#FFF3B0" d="M8 0h10v3h-5v3h-3v8h3v3h5v3H8v-3H4v-3H1V6h3V3h4Z"/>'
            '<path fill="#FDE047" d="M8 17h10v3H8v-3ZM4 14h4v3H4v-3Z"/>'
            "</g>"
        )
        # Subtle drifting moonlit clouds
        scene.append(
            '<g class="cloud-a" style="animation-delay:-8s" opacity=".38">'
            f'{draw_pixel_cloud(0, 38, 0.92, "#3E477D", "#2E3666", "#1F264D")}</g>'
            '<g class="cloud-b" style="animation-delay:-38s" opacity=".34">'
            f'{draw_pixel_cloud(0, 212, 1.05, "#3E477D", "#2E3666", "#1F264D")}</g>'
        )
    else:
        # Sunbeams + Glowing Pixel Sun positioned cleanly left of title!
        scene.append(
            '<g class="ray">'
            '<polygon points="62,0 220,0 470,540 250,540" fill="url(#sunRay)"/>'
            '<polygon points="180,0 290,0 620,540 460,540" fill="url(#sunRay)" opacity=".62"/>'
            "</g>"
            '<circle class="fire-halo" cx="148" cy="74" r="72" fill="url(#sunHalo)"/>'
            '<g transform="translate(124 50)" shape-rendering="crispEdges">'
            '<rect x="9" y="0" width="30" height="48" fill="#FDE047"/>'
            '<rect x="0" y="9" width="48" height="30" fill="#FDE047"/>'
            '<rect x="5" y="5" width="38" height="38" fill="#FEF08A"/>'
            '<rect x="11" y="11" width="26" height="26" fill="#FFFDF0"/>'
            "</g>"
        )
        # Fluffy drifting pixel clouds framed nicely around sky
        scene.append(
            '<g class="cloud-a" style="animation-delay:-6s">'
            f'{draw_pixel_cloud(0, 28, 1.05, "#FFFFFF", "#F8FAFC", "#CBD5E1")}</g>'
            '<g class="cloud-b" style="animation-delay:-34s">'
            f'{draw_pixel_cloud(0, 206, 0.92, "#FFFFFF", "#F1F5F9", "#CBD5E1")}</g>'
            '<g class="cloud-c" style="animation-delay:-52s">'
            f'{draw_pixel_cloud(0, 82, 0.85, "#FFFFFF", "#F8FAFC", "#D6E6F2")}</g>'
        )
        # Tiny gliding pixel birds
        scene.append(
            '<g class="bird" style="animation-delay:-6s" shape-rendering="crispEdges">'
            '<path fill="#356887" d="M640 58h5v3h5v3h5v-3h5v-3h5v3h-4v3h-6v3h-5v-3h-6v-3h-4Z"/>'
            '<path fill="#356887" d="M684 74h4v2h4v3h4v-3h4v-2h4v2h-3v3h-5v2h-4v-2h-5v-3h-3Z"/>'
            "</g>"
        )

    # --- PIXEL-STEPPED ALPINE MOUNTAIN RANGES (WITH SNOW / MOONLIGHT CAPS!) ---
    scene.append(
        draw_pixel_mountains(
            peaks=[(140, 126, 175), (355, 108, 155), (565, 134, 185), (785, 118, 165), (960, 130, 175)],
            base_y=348,
            step=6,
            body_c=mtn_far[0],
            shade_c=mtn_far[1],
            cap_c=mtn_far[2],
        )
    )
    scene.append(
        draw_pixel_mountains(
            peaks=[(70, 84, 135), (265, 92, 150), (470, 78, 130), (675, 90, 145), (890, 82, 140), (1040, 88, 125)],
            base_y=354,
            step=6,
            body_c=mtn_mid[0],
            shade_c=mtn_mid[1],
            cap_c=mtn_mid[2],
        )
    )

    # --- POINTED HORIZON PINE FOREST SILHOUETTE ---
    bg_pines = ['<g shape-rendering="crispEdges">']
    for tx in range(12, 1084, 28):
        sc = rng.uniform(0.75, 1.32)
        by = 348 + rng.randint(-4, 8)
        bg_pines.append(draw_pointed_bg_pine(tx, by, sc, bg_pine[0], bg_pine[1]))
    bg_pines.append("</g>")
    scene.append("".join(bg_pines))

    # --- HERO FRAMING PINE TREES (LEFT & RIGHT) ---
    scene.append(draw_hero_pine(58, 388, 1.32, *fg_pine, light_side=1))
    scene.append(draw_hero_pine(164, 368, 1.02, *fg_pine, light_side=1))
    scene.append(draw_hero_pine(1020, 388, 1.34, *fg_pine, light_side=-1))
    scene.append(draw_hero_pine(910, 368, 1.04, *fg_pine, light_side=-1))

    # --- CAMPSITE MEADOW CLEARING & FOREGROUND GROUND ---
    scene.append(
        f'<g shape-rendering="crispEdges">'
        f'<rect x="0" y="348" width="1080" height="192" fill="{meadow_hi}"/>'
        # Gentle stepped meadow contour bands
        f'<path fill="{meadow_mid}" d="M0 398 h160 v-6 h210 v6 h340 v-6 h210 v6 h160 V540 H0 Z"/>'
        f'<path fill="{meadow_dk}" d="M0 474 h220 v-6 h240 v8 h200 v-8 h220 v6 h200 V540 H0 Z"/>'
        # Pixel-stepped cozy dirt clearing around campfire
        f'<ellipse cx="540" cy="436" rx="188" ry="38" fill="{dirt_c}" opacity=".76"/>'
        f'<ellipse cx="540" cy="436" rx="134" ry="25" fill="{dirt_hi}"/>'
    )
    # Grass blades along tree line
    blades = []
    for gx in range(0, 1080, 10):
        bh = rng.choice([4, 7, 7, 10])
        blades.append(f"M{gx} 352v-{bh}h7v{bh}Z")
    scene.append(f'<path fill="{meadow_hi}" d="{"".join(blades)}"/>')

    # Cozy pixel bushes tucked under framing pines
    scene.append(draw_pixel_bush(12, 378, *bush_c))
    scene.append(draw_pixel_bush(968, 378, *bush_c))

    # Scattered grass tufts, tiny pebbles & blooming wildflowers
    flower_cols = ["#FDE047", "#F87171", "#93C5FD", "#FFFBEB"] if not is_night else ["#94A3B8", "#C7D2FE", "#FDE68A"]
    for idx in range(40):
        fx = rng.randrange(24, 1056)
        fy = rng.randrange(364, 522)
        if 355 < fx < 725 and 395 < fy < 474:
            continue
        scene.append(
            f'<rect x="{fx}" y="{fy}" width="4" height="8" fill="{meadow_dk}"/>'
            f'<rect x="{fx + 5}" y="{fy + 2}" width="4" height="6" fill="{meadow_hi}"/>'
        )
        if idx % 3 == 0:
            fc = flower_cols[idx % len(flower_cols)]
            scene.append(f'<rect x="{fx + 2}" y="{fy - 3}" width="5" height="5" fill="{fc}"/>')
    scene.append("</g>")

    # --- HERO CAMPSITE PROPS ---
    # 1. Cozy A-frame tent on right
    scene.append(draw_camp_tent(694, 294, is_night))
    # 2. Mossy log + animated Ferris crab + glowing laptop + steaming mug on left
    scene.append(draw_mossy_log(174, 412, is_night))
    scene.append(draw_crab_and_laptop(228, 358, is_night))
    # 3. Centerpiece flickering campfire
    scene.append(draw_center_campfire(540, 424, is_night))

    # --- FOREGROUND SWAYING FERNS ---
    scene.append(draw_fern(42, 536, 1, *fern_c, -0.4))
    scene.append(draw_fern(122, 540, 1, *fern_c, -1.7))
    scene.append(draw_fern(1038, 536, -1, *fern_c, -1.1))
    scene.append(draw_fern(958, 540, -1, *fern_c, -2.5))

    # --- TWILIGHT FIREFLIES (NIGHT) ---
    if is_night:
        for i in range(18):
            fx = rng.randrange(46, 1034)
            fy = rng.randrange(236, 486)
            scene.append(
                f'<g transform="translate({fx} {fy})">'
                f'<g class="fly" style="animation-delay:-{(i * 0.67) % 5.2:.1f}s">'
                f'<use href="#firefly"/></g></g>'
            )

    # --- HERO PIXEL TYPOGRAPHY: "hoangdayy" ABOVE "@Hoangg06sv" ---
    # Perfectly proportioned & centered between the framing pines and sun/moon!
    title_svg = (
        '<g class="title-group">'
        + render_pixel_text(
            "hoangdayy",
            cx=540,
            top_y=76,
            unit=8.6,
            fill_ref="url(#titleGrad)",
            outline_color=title_outline,
            extrude_color=title_extrude,
            highlight_color="#FFFFFF",
            gap=1,
            extrude_depth=1,
        )
        + render_pixel_text(
            "@Hoangg06sv",
            cx=540,
            top_y=174,
            unit=4.6,
            fill_ref="url(#subGrad)",
            outline_color=sub_outline,
            extrude_color=sub_extrude,
            highlight_color="#FFFFFF",
            gap=1,
            extrude_depth=1,
        )
        # Tasteful orbiting pixel sparkles cleanly clear of lettering
        + '<g transform="translate(242 98) scale(.82)"><g class="tw"><use href="#sparkle4"/></g></g>'
        + '<g transform="translate(838 102) scale(.88)"><g class="tw" style="animation-delay:-1.2s"><use href="#sparkle4"/></g></g>'
        + '<g transform="translate(746 196) scale(.58)"><g class="tw" style="animation-delay:-2.1s"><use href="#sparkle4"/></g></g>'
        + "</g>"
    )
    scene.append(title_svg)

    border_c = "#6366F1" if is_night else "#FFFFFF"
    border_op = ".24" if is_night else ".36"

    title_tag = f"hoangdayy (@Hoangg06sv) — Animated 16-bit Campfire Banner ({mode.title()})"
    desc_tag = (
        f"Animated pixel-art {mode} pine-forest campsite banner for hoangdayy (@Hoangg06sv), "
        "featuring a scarf-wearing crab coding on a laptop beside a crackling campfire and glowing camp tent."
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="540" '
        f'viewBox="0 0 1080 540" role="img" aria-labelledby="title desc">\n'
        f"<title id=\"title\">{title_tag}</title>\n"
        f"<desc id=\"desc\">{desc_tag}</desc>\n"
        f"{defs}\n"
        f'<g clip-path="url(#bannerFrame)">\n'
        + "\n".join(scene)
        + f'\n<rect x="2" y="2" width="1076" height="536" rx="22" fill="none" '
        f'stroke="{border_c}" stroke-width="3" opacity="{border_op}"/>'
        + "\n</g>\n</svg>\n"
    )


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for mode in ("day", "night"):
        svg = build_banner(mode)
        out = assets / f"banner-{mode}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"Generated {out} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
