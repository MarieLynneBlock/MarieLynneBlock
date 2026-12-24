"""Audio-reactive header rendered from the community sequencer's own WAV.

Every time a visitor adds a note the sequencer rewrites ``sequence.wav`` and
this module turns it into a breathing bar-waveform with name and taglines.
"""

from __future__ import annotations

import re
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import grimoire  # noqa: E402
from nord import (  # noqa: E402
    ASSETS, AURORA, Theme, esc, svg_open, text, update_readme_asset_links, write_pair,
)

WAV_PATH = ASSETS / "sequencer" / "sequence.wav"
OUT_STEM = ASSETS / "header" / "waveform"
README_PATH = ASSETS.parent / "README.md"
HEADER_LINK_RE = re.compile(
    r"assets/header/waveform-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])"
)

WIDTH, HEIGHT = 1200, 300
BARS = 160
BAR_W = 5.0
FIRST, LAST = "Marie-Lynne", "Block"
NAME = f"{FIRST} {LAST}"
TEXT_X = 296
TAGLINES = [
    "AI Expert · Technology Coach",
    "Music Technologist",
    "Creative Coder · Mathemagician · Binary Bard",
    "Sound Designer · Producer · Mastering Engineer",
    "Humanising the AI era, one commit at a time",
]


def load_envelope() -> np.ndarray:
    with wave.open(str(WAV_PATH), "rb") as w:
        frames = w.readframes(w.getnframes())
        width = w.getsampwidth()
    dtype = {1: np.int8, 2: np.int16, 4: np.int32}[width]
    samples = np.frombuffer(frames, dtype=dtype).astype(np.float64)
    samples /= float(np.iinfo(dtype).max)
    # Trim the silent tail so bars span the actual music.
    nonzero = np.flatnonzero(np.abs(samples) > 0.002)
    if nonzero.size:
        samples = samples[: nonzero[-1] + 1]
    chunks = np.array_split(samples, BARS)
    rms = np.array([np.sqrt(np.mean(c ** 2)) if c.size else 0.0 for c in chunks])
    peak = rms.max() or 1.0
    return np.clip(rms / peak, 0.03, 1.0)


def alembic(theme: Theme) -> str:
    """Round flask centred on the origin; its liquid is a travelling sine wave."""
    # Two periods of 40 units on either side, so sliding by one period loops seamlessly.
    surface = "M-80 14" + "".join(f"q10 {-9 if i % 2 == 0 else 9} 20 0" for i in range(8)) + "V70H-80Z"
    flask = "M-11 -56V-19A41 41 0 1 0 11 -19V-56"
    bubbles = "".join(
        f'<circle class="bubble" cx="{x}" cy="46" r="{r}" style="--x:{-x * .8:g}px;animation-delay:-{delay}s"/>'
        for x, r, delay in ((-14, 3, 0), (9, 4, 1.3), (-3, 2.4, 2.4), (17, 2.6, 3.2), (3, 2, 3.9))
    )
    return (
        f'<clipPath id="flask"><path d="{flask}Z"/></clipPath>'
        f'<g clip-path="url(#flask)"><path class="liquid" d="{surface}" fill="{theme.accent}" opacity=".85"/></g>'
        f'<g fill="none" stroke="{theme.text}" stroke-width="1.4">{bubbles}</g>'
        f'<g fill="none" stroke="{theme.text}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{flask}"/><path d="M-17 -56H17"/><path d="M-27 8A30 30 0 0 1 -18 -5" opacity=".6"/></g>'
    )


def render(env: np.ndarray, theme: Theme) -> str:
    cy = HEIGHT / 2
    max_h = HEIGHT * 0.78
    span = WIDTH - 80
    step = span / BARS
    parts = [svg_open(WIDTH, HEIGHT, theme, f"{NAME} — audio-reactive header rendered from the visitor sequencer")]
    parts.append(
        "<defs><style>"
        + grimoire.font_css("roman", "italic") + grimoire.RING_CSS +
        "@keyframes slide{to{transform:translateX(40px)}}"
        ".liquid{animation:slide 3.2s linear infinite}"
        "@keyframes bubble{0%{transform:translateY(0);opacity:0}15%{opacity:1}"
        "55%{transform:translate(var(--x),-62px)}85%{opacity:.9}"
        "100%{transform:translate(var(--x),-108px);opacity:0}}"
        ".bubble{animation:bubble 4.6s ease-in infinite}"
        "@media(prefers-reduced-motion:reduce){.ring,.dash,.liquid,.bubble{animation:none}}"
        "</style></defs>"
    )
    parts.append(
        "<defs>"
        '<linearGradient id="aurora" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{0}" y2="0">'.format(WIDTH)
        + "".join(f'<stop offset="{i / (len(AURORA) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(AURORA))
        + "</linearGradient>"
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{theme.bg}" stop-opacity="0.7"/>'
        f'<stop offset="0.5" stop-color="{theme.bg}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{theme.bg}" stop-opacity="0.7"/></linearGradient>'
        f'<filter id="blur" x="-20%" y="-30%" width="140%" height="160%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="18"/></filter>'
        "</defs>"
    )
    parts.append('<g fill="url(#aurora)" opacity="0.9">')
    for i, v in enumerate(env):
        x = 40 + i * step
        h = max(4.0, v * max_h)
        hi, lo = h * 1.18, max(4.0, h * 0.72)
        dur = 1.8 + (i % 7) * 0.23
        begin = -(i * 0.07)  # negative begin → bars are mid-animation at load, no visible "start"
        parts.append(
            f'<rect x="{x:.1f}" y="{cy - h / 2:.1f}" width="{BAR_W}" height="{h:.1f}" rx="2.5">'
            f'<animate attributeName="height" values="{h:.1f};{hi:.1f};{lo:.1f};{h:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1"/>'
            f'<animate attributeName="y" values="{cy - h / 2:.1f};{cy - hi / 2:.1f};{cy - lo / 2:.1f};{cy - h / 2:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1"/>'
            "</rect>"
        )
    parts.append("</g>")
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" rx="12" fill="url(#fade)"/>')
    # Soft backing so the emblem, name and taglines stay legible over the bars.
    parts.append(
        f'<g fill="{theme.bg}" filter="url(#blur)"><circle cx="154" cy="{cy}" r="118" opacity=".95"/>'
        f'<rect x="{TEXT_X - 26}" y="{cy - 72}" width="690" height="146" rx="40" opacity=".84"/></g>'
    )
    parts.append(
        f'<g transform="translate(154 {cy})">{grimoire.ring(108, theme.text, theme.accent)}{alembic(theme)}</g>'
    )
    # Name + rotating taglines
    parts.append(
        f'<text x="{TEXT_X}" y="{cy + 8}" fill="{theme.text}" font-family="{grimoire.SERIF}" font-size="78">'
        f'{esc(FIRST)} <tspan font-style="italic" fill="{theme.accent}">{esc(LAST)}</tspan></text>'
    )
    per = 4.0
    total = per * len(TAGLINES)
    for i, line in enumerate(TAGLINES):
        a, b = i / len(TAGLINES), (i + 1) / len(TAGLINES)
        fade = 0.12 / len(TAGLINES)
        key_times = f"0;{a:.4f};{a + fade:.4f};{b - fade:.4f};{b:.4f};1"
        values = "0;0;1;1;0;0"
        parts.append(
            f'<text x="{TEXT_X + 4}" y="{cy + 52}" fill="{theme.text}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="20" opacity="0">{esc(line)}'
            f'<animate attributeName="opacity" values="{values}" keyTimes="{key_times}" dur="{total:.1f}s" repeatCount="indefinite"/>'
            "</text>"
        )
    parts.append(text(WIDTH - 40, HEIGHT - 18, "themunchkinalgorithm.world", theme.muted, 13, anchor="end"))
    parts.append("</svg>")
    return "".join(parts)


def update_readme_links(paths: list[Path]) -> None:
    update_readme_asset_links(paths, README_PATH, HEADER_LINK_RE, "waveform")


def render_all() -> list[Path]:
    env = load_envelope()
    paths = write_pair(OUT_STEM, lambda t: render(env, t))
    update_readme_links(paths)
    return paths


if __name__ == "__main__":
    for p in render_all():
        print(f"wrote {p.relative_to(ASSETS.parent)} ({p.stat().st_size // 1024} KB)")
