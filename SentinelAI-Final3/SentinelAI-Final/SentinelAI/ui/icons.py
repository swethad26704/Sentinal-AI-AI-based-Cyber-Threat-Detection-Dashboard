"""Inline SVG icons (24x24, stroke based), the logo and the hero illustration."""

_PATHS = {
    "upload": '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
    "cloud": '<path d="M7 18a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 18 9.5a4 4 0 0 1-.5 8.5"/><path d="M12 21v-8M9 15.5l3-3 3 3"/>',
    "analysis": '<circle cx="6" cy="6" r="2.2"/><circle cx="18" cy="7" r="2.2"/><circle cx="12" cy="18" r="2.2"/><path d="M8 6.4l8 .4M7.2 8l3.6 8M16.8 9l-3.6 7"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.8-3.4 8-8 9-4.6-1-8-4.2-8-9V6z"/>',
    "shield-check": '<path d="M12 3l8 3v6c0 4.8-3.4 8-8 9-4.6-1-8-4.2-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "report": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    "database": '<ellipse cx="12" cy="5.5" rx="7" ry="2.8"/><path d="M5 5.5v6.5c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8V5.5M5 12v6.5c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8V12"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.6 2.6 0 1 1 3.6 2.4c-.7.4-1.1.9-1.1 1.8M12 17h.01"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "alert": '<path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.5h.01"/>',
    "bulb": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r=".8"/>',
    "gauge": '<path d="M4 16a8 8 0 1 1 16 0"/><path d="M12 16l4-5"/><circle cx="12" cy="16" r="1"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    "download": '<path d="M12 4v12M7 11l5 5 5-5"/><path d="M4 18v1a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-1"/>',
    "user": '<circle cx="12" cy="8" r="3.6"/><path d="M4.5 20a7.5 7.5 0 0 1 15 0"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 12.5l9 5 9-5M3 17l9 5 9-5"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "inbox": '<path d="M4 13l2-8h12l2 8M4 13v6a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-6M4 13h4.5l1 2h5l1-2H20"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 7l8.5 6 8.5-6"/>',
}


def icon(name: str, size: int = 20, stroke: float = 1.8) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_PATHS[name]}</svg>')


def logo(size: int = 28, uid: str = "lg") -> str:
    """Shield mark with a lock cut-out."""
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" aria-hidden="true">'
            f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6cb2ff"/>'
            f'<stop offset="1" stop-color="#2f5fff"/></linearGradient></defs>'
            f'<path d="M24 3l17 6.5v13C41 33.5 34 41.5 24 45 14 41.5 7 33.5 7 22.5v-13z" fill="url(#{uid})"/>'
            f'<path d="M24 8l12.5 4.8v9.7c0 7.6-5 13.5-12.5 16.4-7.5-2.9-12.5-8.8-12.5-16.4v-9.7z" fill="#0a1636" fill-opacity=".55"/>'
            f'<rect x="18" y="22" width="12" height="9.5" rx="2" fill="#e8f1ff"/>'
            f'<path d="M20.5 22v-2.6a3.5 3.5 0 0 1 7 0V22" fill="none" stroke="#e8f1ff" stroke-width="2.2" stroke-linecap="round"/>'
            f'</svg>')


def hero_shield() -> str:
    """Large glowing shield with orbiting rings for the home page."""
    nodes = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" class="node n{i}"/>'
        for i, (x, y, r, c) in enumerate([(210, 28, 5, "#38bdf8"), (352, 112, 4, "#6cb2ff"), (378, 262, 5, "#38bdf8"),
                                          (92, 330, 4, "#6cb2ff"), (46, 170, 5, "#38bdf8"), (300, 380, 3.5, "#7c9cff")]))
    return f'''
<div class="hero-art">
<svg viewBox="0 0 420 420" role="img" aria-label="Shield with a lock">
<defs>
<radialGradient id="hg-glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#2f7bff" stop-opacity=".55"/><stop offset=".6" stop-color="#2f7bff" stop-opacity=".12"/><stop offset="1" stop-color="#2f7bff" stop-opacity="0"/></radialGradient>
<linearGradient id="hg-body" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7cc0ff"/><stop offset=".55" stop-color="#2f6bff"/><stop offset="1" stop-color="#1536b8"/></linearGradient>
<linearGradient id="hg-inner" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d2a73"/><stop offset="1" stop-color="#071a4d"/></linearGradient>
<linearGradient id="hg-lock" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe3ff"/><stop offset="1" stop-color="#5aa9ff"/></linearGradient>
<filter id="hg-blur"><feGaussianBlur stdDeviation="10"/></filter>
</defs>
<circle cx="210" cy="210" r="205" fill="url(#hg-glow)"/>
<g class="ring ring-a"><circle cx="210" cy="210" r="168" fill="none" stroke="#2f6bff" stroke-opacity=".35" stroke-dasharray="3 9"/></g>
<circle cx="210" cy="210" r="136" fill="none" stroke="#38bdf8" stroke-opacity=".22"/>
<g class="ring ring-b"><circle cx="210" cy="210" r="190" fill="none" stroke="#6cb2ff" stroke-opacity=".25" stroke-dasharray="1 14" stroke-linecap="round"/></g>
{nodes}
<g class="shield-float">
<path d="M210 70l96 36v86c0 62-40 104-96 126-56-22-96-64-96-126v-86z" fill="#2f6bff" opacity=".55" filter="url(#hg-blur)"/>
<path d="M210 66l98 37v89c0 64-41 107-98 130-57-23-98-66-98-130v-89z" fill="url(#hg-body)"/>
<path d="M210 84l82 31v77c0 54-34 91-82 111-48-20-82-57-82-111v-77z" fill="url(#hg-inner)"/>
<path d="M210 84l82 31v77c0 54-34 91-82 111z" fill="#2f6bff" opacity=".12"/>
<rect x="172" y="192" width="76" height="62" rx="10" fill="url(#hg-lock)"/>
<path d="M186 192v-16a24 24 0 0 1 48 0v16" fill="none" stroke="url(#hg-lock)" stroke-width="12" stroke-linecap="round"/>
<circle cx="210" cy="219" r="7" fill="#0d2a73"/><rect x="207" y="222" width="6" height="16" rx="3" fill="#0d2a73"/>
</g>
</svg>
</div>'''
