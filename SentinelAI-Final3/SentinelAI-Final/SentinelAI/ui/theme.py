"""Theme injection and tiny HTML helpers shared by every view."""
from __future__ import annotations

import re
from functools import lru_cache
from html import escape

import streamlit as st

from core.config import ASSETS_DIR
from .icons import icon


def clean(markup: str) -> str:
    """Flatten HTML to one line so Markdown never mistakes it for a code block."""
    return "".join(line.strip() for line in markup.strip().splitlines())


def html(markup: str) -> None:
    st.markdown(clean(markup), unsafe_allow_html=True)


@lru_cache(maxsize=1)
def _css() -> str:
    css = "\n".join((ASSETS_DIR / f).read_text(encoding="utf-8") for f in ("styles.css", "features.css")
                    if (ASSETS_DIR / f).exists())
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return re.sub(r"\s+", " ", css).strip()


def inject() -> None:
    st.markdown(f"<style>{_css()}</style>", unsafe_allow_html=True)


def topbar() -> None:
    html(f'<div class="topbar"><span>Welcome</span><span class="avatar">{icon("user", 16)}</span></div>')


def page_header(title: str, subtitle: str = "", badge: str = "") -> None:
    html(f'''<div class="page-head"><div><h1 class="page-title">{escape(title)}</h1>
    <p class="page-sub">{escape(subtitle)}</p></div>{badge}</div>''')


def notice(kind: str, message: str) -> None:
    name = "alert" if kind == "error" else "bulb"
    html(f'<div class="notice {kind}">{icon(name, 20)}<div>{escape(message)}</div></div>')


def empty_state(title: str, text: str, icon_name: str = "inbox") -> None:
    html(f'<div class="card empty"><div class="ic">{icon(icon_name, 30)}</div><b>{escape(title)}</b><span>{escape(text)}</span></div>')
