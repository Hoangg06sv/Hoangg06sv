"""Embed the original 16-bit illustrated Day & Night banners inside lightweight animated SVGs
with precision-aligned atmospheric & lighting animations (flickering campfire flames, rising
embers & heat smoke, curling coffee steam, breathing tent lantern & laptop screen glow,
twinkling stars, shooting stars, fireflies, sunbeams, and drifting forest motes).
Zero external dependencies (Python standard library only).
"""

import base64
from pathlib import Path
from random import Random

SHARED_CSS = """
  @keyframes flameDance {
    0%, 100% { transform: scale(1, 1) translateY(0px); opacity: .30; }
    24% { transform: scale(0.90, 1.18) translateY(-3px); opacity: .78; }
    52% { transform: scale(1.09, 0.86) translateY(2px); opacity: .24; }
    78% { transform: scale(0.94, 1.13) translateY(-2px); opacity: .72; }
  }
  @keyframes flameCore {
    0%, 100% { transform: scale(1.06, 0.92); opacity: .35; }
    38% { transform: scale(0.90, 1.16) translateY(-2px); opacity: .85; }
    70% { transform: scale(1.07, 0.94); opacity: .40; }
  }
  @keyframes fireBreath {
    0%, 100% { opacity: .45; transform: scale(0.94); }
    35% { opacity: 1; transform: scale(1.09); }
    68% { opacity: .58; transform: scale(0.97); }
  }
  @keyframes lanternBreath {
    0%, 100% { opacity: .42; transform: scale(0.92); }
    50% { opacity: 1; transform: scale(1.10); }
  }
  @keyframes screenPulse {
    0%, 100% { opacity: .32; }
    45% { opacity: .92; }
    70% { opacity: .52; }
  }
  @keyframes emberRiseA {
    0% { transform: translate(0px, 0px) scale(1); opacity: 0; }
    12% { opacity: 1; }
    60% { transform: translate(11px, -68px) scale(.92); opacity: .85; }
    100% { transform: translate(-7px, -138px) scale(.45); opacity: 0; }
  }
  @keyframes emberRiseB {
    0% { transform: translate(0px, 0px) scale(1); opacity: 0; }
    14% { opacity: .95; }
    58% { transform: translate(-12px, -62px) scale(.9); opacity: .82; }
    100% { transform: translate(8px, -126px) scale(.4); opacity: 0; }
  }
  @keyframes smokeDrift {
    0% { transform: translate(0px, 0px) scale(.72); opacity: 0; }
    24% { opacity: .42; }
    72% { transform: translate(9px, -72px) scale(1.25); opacity: .20; }
    100% { transform: translate(-5px, -118px) scale(1.55); opacity: 0; }
  }
  @keyframes steamCurl {
    0% { transform: translate(0px, 0px) scale(.75); opacity: 0; }
    28% { opacity: .72; }
    68% { transform: translate(5px, -24px) scale(1.08); opacity: .42; }
    100% { transform: translate(-3px, -46px) scale(1.25); opacity: 0; }
  }
  @keyframes twinkle {
    0%, 100% { opacity: .18; transform: scale(.78); }
    50% { opacity: 1; transform: scale(1.18); }
  }
  @keyframes starPulse {
    0%, 100% { opacity: .22; }
    50% { opacity: .96; }
  }
  @keyframes shootStar {
    0%, 76% { transform: translate(0px, 0px); opacity: 0; }
    80% { opacity: 1; }
    93% { transform: translate(210px, 68px); opacity: 0; }
    100% { transform: translate(210px, 68px); opacity: 0; }
  }
  @keyframes flyFloatA {
    0%, 100% { transform: translate(0px, 0px); opacity: .24; }
    30% { transform: translate(12px, -14px); opacity: .98; }
    65% { transform: translate(-7px, -24px); opacity: .52; }
    85% { transform: translate(-11px, -8px); opacity: .92; }
  }
  @keyframes flyFloatB {
    0%, 100% { transform: translate(0px, 0px); opacity: .30; }
    35% { transform: translate(-14px, -12px); opacity: 1; }
    70% { transform: translate(8px, -22px); opacity: .46; }
  }
  @keyframes rayShimmer {
    0%, 100% { opacity: .38; transform: translateX(0px); }
    50% { opacity: .88; transform: translateX(8px); }
  }
  @keyframes moteDrift {
    0%, 100% { transform: translate(0px, 0px); opacity: .15; }
    40% { transform: translate(18px, -16px); opacity: .85; }
    80% { transform: translate(32px, -6px); opacity: .35; }
  }
  @keyframes birdSoar {
    0% { transform: translate(-90px, 10px); opacity: 0; }
    10% { opacity: .78; }
    50% { transform: translate(140px, -14px); opacity: .82; }
    88% { opacity: .72; }
    100% { transform: translate(380px, 2px); opacity: 0; }
  }
  @keyframes leafFall {
    0% { transform: translate(0px, 0px) rotate(0deg); opacity: 0; }
    12% { opacity: .88; }
    45% { transform: translate(32px, 110px) rotate(45deg); opacity: .85; }
    78% { transform: translate(-14px, 215px) rotate(-25deg); opacity: .72; }
    100% { transform: translate(22px, 300px) rotate(35deg); opacity: 0; }
  }
  @keyframes cloudDrift {
    0% { transform: translateX(-110px); opacity: 0; }
    15% { opacity: .34; }
    85% { opacity: .34; }
    100% { transform: translateX(420px); opacity: 0; }
  }
  @keyframes moonBreath {
    0%, 100% { opacity: .42; transform: scale(.94); }
    50% { opacity: .96; transform: scale(1.08); }
  }
  .flame-a { animation: flameDance 1.15s ease-in-out infinite; }
  .flame-b { animation: flameCore 0.88s ease-in-out infinite; }
  .fire-glow { animation: fireBreath 1.7s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  .lantern-glow { animation: lanternBreath 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  .screen-glow { animation: screenPulse 3.0s ease-in-out infinite; }
  .ember-a { animation: emberRiseA 2.8s ease-out infinite; }
  .ember-b { animation: emberRiseB 3.3s ease-out infinite; }
  .smoke { animation: smokeDrift 4.4s ease-out infinite; }
  .steam { animation: steamCurl 3.0s ease-out infinite; }
  .tw { animation: twinkle 2.4s ease-in-out infinite; }
  .sp { animation: starPulse 2.3s ease-in-out infinite; }
  .shoot1 { animation: shootStar 5.8s ease-in infinite; }
  .shoot2 { animation: shootStar 8.2s ease-in infinite; animation-delay: -2.9s; }
  .shoot3 { animation: shootStar 10.4s ease-in infinite; animation-delay: -6.1s; }
  .fly-a { animation: flyFloatA 5.0s ease-in-out infinite; }
  .fly-b { animation: flyFloatB 5.8s ease-in-out infinite; }
  .ray { animation: rayShimmer 5.2s ease-in-out infinite; }
  .mote { animation: moteDrift 6.4s ease-in-out infinite; }
  .leaf { animation: leafFall 9.2s ease-in-out infinite; }
  .cloud-wisp { animation: cloudDrift 28s linear infinite; }
  .bird { animation: birdSoar 16s linear infinite; }
  .moon-glow { animation: moonBreath 4.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""


def build_campfire_fx(cx: int, base_y: int, is_night: bool) -> str:
    """Seamless additive firelight halo, flickering pixel flames, rising embers, and smoke."""
    parts: list[str] = []

    # 1. Warm pulsating firelight glow over stone ring, logs, and clearing
    parts.append(
        f'<g style="mix-blend-mode:screen">'
        f'<ellipse class="fire-glow" cx="{cx}" cy="{base_y + 4}" '
        f'rx="{175 if is_night else 112}" ry="{62 if is_night else 38}" fill="url(#groundFire)"/>'
        f'<circle class="fire-glow" cx="{cx}" cy="{base_y - 34}" '
        f'r="{122 if is_night else 78}" fill="url(#airFire)"/>'
        f"</g>"
    )

    # 2. Translucent flickering pixel flame highlight layered cleanly over painted flames
    parts.append(
        f'<g transform="translate({cx} {base_y - 6})" style="mix-blend-mode:screen" shape-rendering="crispEdges">'
        f'<g class="flame-a">'
        f'<path fill="#FF8C24" opacity="{".50" if is_night else ".42"}" '
        f'd="M-24 0v-14h-4v-14h6v-10h5v7h4v-18h5v-10h6v10h5v11h5v-8h5v12h4v14h-3v16Z"/>'
        f"</g>"
        f'<g class="flame-b">'
        f'<path fill="#FFE066" opacity="{".58" if is_night else ".48"}" '
        f'd="M-14 0v-10h3v-12h5v-13h6v-9h4v11h5v13h3v20Z"/>'
        f'<path fill="#FFFDF0" opacity="{".55" if is_night else ".45"}" '
        f'd="M-7 0v-10h3v-9h6v9h3v10Z"/>'
        f"</g></g>"
    )

    # 3. Soft curling campfire heat smoke drifting upward
    smoke_col = "#E2E8F0" if not is_night else "#94A3B8"
    smoke_op = ".55" if not is_night else ".26"
    for sx, sy, sw, dly in [
        (cx - 10, base_y - 84, 22, -0.4),
        (cx + 6, base_y - 96, 18, -2.0),
        (cx - 4, base_y - 108, 24, -3.5),
    ]:
        parts.append(
            f'<g transform="translate({sx} {sy})">'
            f'<g class="smoke" style="animation-delay:{dly:.1f}s" shape-rendering="crispEdges">'
            f'<rect x="{-sw // 2}" y="-6" width="{sw}" height="10" rx="4" fill="{smoke_col}" opacity="{smoke_op}"/>'
            f'<rect x="{-sw // 2 + 4}" y="-13" width="{sw - 8}" height="8" rx="3" fill="{smoke_col}" opacity="{smoke_op}"/>'
            f"</g></g>"
        )

    # 4. Glowing animated rising pixel embers!
    embers = [
        (cx - 18, base_y - 46, 5, "#FDE047", "ember-a", -0.2),
        (cx + 14, base_y - 52, 4, "#FB923C", "ember-b", -0.9),
        (cx - 4, base_y - 60, 5, "#FFFBEB", "ember-a", -1.6),
        (cx + 22, base_y - 44, 4, "#FDE047", "ember-b", -2.3),
        (cx - 24, base_y - 38, 4, "#F97316", "ember-a", -2.8),
        (cx + 6, base_y - 54, 4, "#FEF08A", "ember-b", -1.3),
        (cx - 11, base_y - 66, 4, "#FB923C", "ember-a", -2.1),
        (cx + 18, base_y - 58, 3, "#FFFBEB", "ember-b", -0.5),
    ]
    for ex, ey, sz, col, cls, dly in embers:
        parts.append(
            f'<g transform="translate({ex} {ey})">'
            f'<g class="{cls}" style="animation-delay:{dly:.1f}s">'
            f'<circle r="{sz * 2.2:.1f}" fill="url(#emberGlow)"/>'
            f'<rect x="{-sz / 2:.1f}" y="{-sz / 2:.1f}" width="{sz}" height="{sz}" fill="{col}"/>'
            f"</g></g>"
        )

    return "\n".join(parts)


def build_coffee_steam(mx: int, my: int, is_night: bool) -> str:
    """Delicate curling pixel steam rising right out of the coffee mug."""
    op = ".56" if not is_night else ".46"
    parts = []
    for dx, dy, dly in [(-5, -2, -0.2), (3, -5, -1.3), (-1, -8, -2.4)]:
        parts.append(
            f'<g transform="translate({mx + dx} {my + dy})">'
            f'<g class="steam" style="animation-delay:{dly:.1f}s" shape-rendering="crispEdges">'
            f'<rect x="0" y="0" width="5" height="5" fill="#FFFFFF" opacity="{op}"/>'
            f'<rect x="3" y="-6" width="5" height="5" fill="#FFFFFF" opacity="{op}"/>'
            f'<rect x="1" y="-12" width="4" height="5" fill="#FFFFFF" opacity=".32"/>'
            f"</g></g>"
        )
    return "\n".join(parts)


def build_day_overlays() -> str:
    rng = Random(701)
    parts: list[str] = []

    # 1. Warm volumetric golden sunbeams gently shimmering diagonally from top-left
    parts.append(
        '<g style="mix-blend-mode:screen">'
        '<g class="ray">'
        '<polygon points="165,0 295,0 595,385 435,385" fill="url(#sunBeam)"/>'
        "</g>"
        '<g class="ray" style="animation-delay:-3.1s">'
        '<polygon points="275,0 375,0 670,360 545,360" fill="url(#sunBeam)" opacity=".75"/>'
        "</g>"
        '<g class="ray" style="animation-delay:-1.7s">'
        '<polygon points="85,0 165,0 410,360 305,360" fill="url(#sunBeam)" opacity=".6"/>'
        "</g>"
        "</g>"
    )

    # 2. Delicate drifting sky cloud wisps + gliding distant pixel birds across the blue sky
    parts.append(
        '<g transform="translate(330 48)" shape-rendering="crispEdges">'
        '<g class="cloud-wisp" style="animation-delay:-8s">'
        '<rect x="0" y="8" width="66" height="8" rx="3" fill="#FFFDF5"/>'
        '<rect x="14" y="0" width="38" height="10" rx="3" fill="#FFFDF5"/>'
        "</g></g>"
        '<g transform="translate(360 36)" shape-rendering="crispEdges">'
        '<g class="bird" style="animation-delay:-5s">'
        '<path fill="#3D6278" d="M0 0h4v2h4v2h4v-2h4v-2h4v2h-3v2h-5v2h-4v-2h-5v-2h-3Z"/>'
        '<path fill="#3D6278" d="M44 16h3v2h3v2h3v-2h3v-2h3v2h-2v2h-4v2h-3v-2h-4v-2h-2Z"/>'
        "</g></g>"
    )

    # 2b. Gentle falling forest leaves drifting lazily from the pine boughs
    for lx, ly, lcol, dly in [
        (178, 128, "#86C257", -1.2),
        (882, 146, "#6FB04B", -4.6),
        (256, 176, "#A3D468", -7.1),
        (812, 198, "#86C257", -2.8),
    ]:
        parts.append(
            f'<g transform="translate({lx} {ly})" shape-rendering="crispEdges">'
            f'<g class="leaf" style="animation-delay:{dly:.1f}s">'
            f'<rect x="0" y="0" width="6" height="4" fill="{lcol}"/>'
            f'<rect x="3" y="3" width="5" height="3" fill="#4E8B3B"/>'
            f"</g></g>"
        )

    # 3. Sunlit golden dust motes / forest pollen lazily floating across the glade
    for idx in range(18):
        mx = rng.randrange(110, 960)
        my = rng.randrange(120, 540)
        if 300 < mx < 780 and 130 < my < 285:
            continue  # keep title text super crisp
        sz = rng.choice([3, 3, 4])
        dly = -((idx * 0.85) % 7.4)
        parts.append(
            f'<g transform="translate({mx} {my})">'
            f'<g class="mote" style="animation-delay:{dly:.1f}s">'
            f'<circle r="8" fill="url(#sunMote)"/>'
            f'<rect x="{-sz / 2:.1f}" y="{-sz / 2:.1f}" width="{sz}" height="{sz}" fill="#FFFDF0" opacity=".88"/>'
            f"</g></g>"
        )

    # 4. Subtle title glints (clear of letters)
    for sx, sy, sc, dly in [(298, 144, 0.72, -0.3), (784, 148, 0.82, -1.6), (684, 258, 0.56, -2.2)]:
        parts.append(
            f'<g transform="translate({sx} {sy}) scale({sc})">'
            f'<g class="tw" style="animation-delay:{dly:.1f}s"><use href="#sparkle4"/></g></g>'
        )

    # 5. Subtle warm laptop screen light & coffee mug steam (mug on rock at 680, 496)
    parts.append(build_coffee_steam(680, 492, is_night=False))

    # 6. Crackling daytime campfire (center 540, 494)
    parts.append(build_campfire_fx(540, 494, is_night=False))

    return "\n".join(parts)


def build_night_overlays() -> str:
    rng = Random(909)
    parts: list[str] = []

    # 1. Soft breathing lunar halo centered directly on the painted crescent moon (266, 76)
    parts.append(
        '<g style="mix-blend-mode:screen">'
        '<circle class="moon-glow" cx="266" cy="76" r="96" fill="url(#moonGlow)"/>'
        "</g>"
    )

    # 2. Animated twinkling glints aligned DIRECTLY over the existing painted night stars!
    painted_stars = [
        (604, 48, 0.95, -0.3),
        (393, 94, 0.75, -1.4),
        (818, 126, 0.82, -2.1),
        (352, 50, 0.65, -0.9),
        (944, 74, 0.62, -1.8),
        (44, 156, 0.58, -2.4),
    ]
    for sx, sy, sc, dly in painted_stars:
        parts.append(
            f'<g transform="translate({sx} {sy}) scale({sc})">'
            f'<g class="tw" style="animation-delay:{dly:.1f}s"><use href="#sparkle4"/></g></g>'
        )

    # Extra subtle twinkling tiny star glints in the open upper night sky
    for idx in range(22):
        sx = rng.randrange(18, 1062)
        sy = rng.randrange(12, 118)
        if 210 < sx < 315 and 30 < sy < 118:
            continue  # keep crescent moon crisp
        sz = rng.choice([2, 3])
        col = "#FFF7CC" if idx % 2 == 0 else "#C7D2FE"
        dly = -((idx * 0.41) % 2.6)
        parts.append(
            f'<rect class="sp" style="animation-delay:{dly:.1f}s" '
            f'x="{sx}" y="{sy}" width="{sz}" height="{sz}" fill="{col}"/>'
        )

    # 3. Three staggered animated shooting stars streaking gracefully across the upper sky
    parts.append(
        '<g class="shoot1">'
        '<line x1="350" y1="18" x2="416" y2="39" stroke="url(#shootTail)" stroke-width="3" stroke-linecap="round"/>'
        '<rect x="414" y="37" width="5" height="5" fill="#FFFDF0"/>'
        "</g>"
        '<g class="shoot2">'
        '<line x1="680" y1="18" x2="738" y2="37" stroke="url(#shootTail)" stroke-width="2.5" stroke-linecap="round"/>'
        '<rect x="736" y="35" width="4" height="4" fill="#FFFDF0"/>'
        "</g>"
        '<g class="shoot3">'
        '<line x1="510" y1="14" x2="570" y2="34" stroke="url(#shootTail)" stroke-width="2.5" stroke-linecap="round"/>'
        '<rect x="568" y="32" width="4" height="4" fill="#FFFDF0"/>'
        "</g>"
    )

    # 4. Warm breathing glow directly over the hanging tent lantern (750, 394)
    parts.append(
        '<g style="mix-blend-mode:screen">'
        '<circle class="lantern-glow" cx="750" cy="394" r="56" fill="url(#lanternCore)"/>'
        '<ellipse class="lantern-glow" cx="750" cy="416" rx="92" ry="74" fill="url(#lanternSpill)"/>'
        "</g>"
    )

    # 5. Subtle pulsing cyan-white glow from the laptop screen (384, 418) onto the crab
    parts.append(
        '<g style="mix-blend-mode:screen">'
        '<ellipse class="screen-glow" cx="378" cy="416" rx="68" ry="44" fill="url(#laptopGlow)"/>'
        "</g>"
    )

    # 6. Delicate curling hot steam rising from the coffee mug on the mossy log (234, 424)
    parts.append(build_coffee_steam(234, 422, is_night=True))

    # 7. Crackling nighttime campfire (center 542, 496)
    parts.append(build_campfire_fx(542, 496, is_night=True))

    # 8. 20 glowing golden fireflies drifting softly around pines, log, tent, and meadow!
    firefly_spots = [
        (166, 392), (254, 356), (292, 312), (438, 352), (484, 412),
        (618, 378), (656, 344), (702, 506), (854, 396), (898, 374),
        (952, 444), (112, 462), (204, 524), (412, 508), (642, 442),
        (824, 314), (922, 294), (154, 286), (576, 336), (784, 488),
    ]
    for idx, (fx, fy) in enumerate(firefly_spots):
        cls = "fly-a" if idx % 2 == 0 else "fly-b"
        dly = -((idx * 0.71) % 6.0)
        parts.append(
            f'<g transform="translate({fx} {fy})">'
            f'<g class="{cls}" style="animation-delay:{dly:.1f}s">'
            f'<use href="#firefly"/></g></g>'
        )

    return "\n".join(parts)


def build_animated_banner(mode: str, jpg_path: Path) -> str:
    is_night = mode == "night"
    b64 = base64.b64encode(jpg_path.read_bytes()).decode("ascii")
    overlays = build_night_overlays() if is_night else build_day_overlays()

    defs = f"""
<defs>
  <clipPath id="bannerFrame"><rect width="1080" height="608" rx="24"/></clipPath>
  <radialGradient id="groundFire">
    <stop offset="0%" stop-color="#FFAE34" stop-opacity="{'.52' if is_night else '.34'}"/>
    <stop offset="56%" stop-color="#F97316" stop-opacity="{'.22' if is_night else '.12'}"/>
    <stop offset="100%" stop-color="#F97316" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="airFire">
    <stop offset="0%" stop-color="#FFE066" stop-opacity="{'.44' if is_night else '.28'}"/>
    <stop offset="54%" stop-color="#FF7828" stop-opacity="{'.18' if is_night else '.10'}"/>
    <stop offset="100%" stop-color="#FF7828" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="emberGlow">
    <stop offset="0%" stop-color="#FFF2A6" stop-opacity=".92"/>
    <stop offset="100%" stop-color="#FF7B24" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="lanternCore">
    <stop offset="0%" stop-color="#FFF7C2" stop-opacity=".72"/>
    <stop offset="48%" stop-color="#FFB74D" stop-opacity=".32"/>
    <stop offset="100%" stop-color="#FF8F00" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="lanternSpill">
    <stop offset="0%" stop-color="#FFA726" stop-opacity=".34"/>
    <stop offset="65%" stop-color="#F57C00" stop-opacity=".12"/>
    <stop offset="100%" stop-color="#F57C00" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="laptopGlow">
    <stop offset="0%" stop-color="#BAE6FD" stop-opacity=".46"/>
    <stop offset="58%" stop-color="#38BDF8" stop-opacity=".18"/>
    <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="moonGlow">
    <stop offset="0%" stop-color="#FFF9CC" stop-opacity=".44"/>
    <stop offset="52%" stop-color="#C7D2FE" stop-opacity=".15"/>
    <stop offset="100%" stop-color="#C7D2FE" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="flyGlow">
    <stop offset="0%" stop-color="#FEF08A" stop-opacity=".95"/>
    <stop offset="55%" stop-color="#FACC15" stop-opacity=".32"/>
    <stop offset="100%" stop-color="#FACC15" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sunMote">
    <stop offset="0%" stop-color="#FFFDF0" stop-opacity=".82"/>
    <stop offset="100%" stop-color="#FDE047" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="sunBeam" x1="0" y1="0" x2="0.45" y2="1">
    <stop offset="0%" stop-color="#FFFBEB" stop-opacity=".30"/>
    <stop offset="65%" stop-color="#FEF3C7" stop-opacity=".12"/>
    <stop offset="100%" stop-color="#FEF3C7" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="shootTail" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#FFFDF0" stop-opacity="0"/>
    <stop offset="100%" stop-color="#FFFDF0" stop-opacity=".92"/>
  </linearGradient>
  <g id="sparkle4">
    <path fill="#FFFDF0" d="M-1.5-8h3v6.5H8v3h-6.5V8h-3v-6.5H-8v-3h6.5Z"/>
  </g>
  <g id="firefly">
    <circle r="12" fill="url(#flyGlow)"/>
    <rect x="-2" y="-2" width="4" height="4" fill="#FFFDF0"/>
  </g>
  <style>{SHARED_CSS}</style>
</defs>
"""

    title = f"hoangdayy (@Hoangg06sv) — Live Animated 16-bit Campfire Banner ({mode.title()})"
    desc = (
        f"Animated 16-bit pixel-art {mode} forest campfire scene for hoangdayy (@Hoangg06sv) "
        "with crackling firelight, rising embers, steaming coffee, glowing tent lantern, and live sky effects."
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="608" '
        f'viewBox="0 0 1080 608" role="img" aria-labelledby="title desc">\n'
        f"<title id=\"title\">{title}</title>\n"
        f"<desc id=\"desc\">{desc}</desc>\n"
        f"{defs}\n"
        f'<g clip-path="url(#bannerFrame)">\n'
        f'  <image width="1080" height="608" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64}"/>\n'
        f"{overlays}\n"
        f"</g>\n</svg>\n"
    )


def main() -> None:
    repo = Path(__file__).resolve().parent.parent
    jpg_dir = repo.parent / "banner_jpg"
    assets = repo / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for mode in ("day", "night"):
        svg = build_animated_banner(mode, jpg_dir / f"banner-{mode}.jpg")
        out = assets / f"banner-{mode}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"Generated {out} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
