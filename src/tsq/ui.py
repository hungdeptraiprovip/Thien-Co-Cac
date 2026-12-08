"""Phần dùng chung của giao diện Streamlit: nạp dữ liệu có bộ nhớ đệm và các hàm vẽ biểu đồ Altair."""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from . import analysis, config, db

BLUE = "#306998"
GOLD = "#E0A526"
GREEN = "#2E9E6B"
RED = "#D6504A"


def setup(title: str, icon: str = "📊"):
    st.title(f"{icon} {title}")
    try:
        db.ensure_app_db()
    except FileNotFoundError as exc:
        st.error(str(exc))
        st.stop()


def version() -> int:
    return config.APP_DB.stat().st_mtime_ns if config.APP_DB.exists() else 0


@st.cache_data(show_spinner=False)
def load_players(_v: int) -> pd.DataFrame:
    con = db.connect()
    try:
        return analysis.players(con)
    finally:
        con.close()


@st.cache_data(show_spinner=False)
def load_events(_v: int) -> pd.DataFrame:
    con = db.connect()
    try:
        return analysis.events(con)
    finally:
        con.close()


@st.cache_data(show_spinner=False)
def load_fights(_v: int) -> pd.DataFrame:
    con = db.connect()
    try:
        return analysis.fights(con)
    finally:
        con.close()


@st.cache_data(show_spinner=False)
def load_sql(_v: int, name: str) -> pd.DataFrame:
    con = db.connect()
    try:
        return getattr(analysis, name)(con)
    finally:
        con.close()


@st.cache_data(show_spinner=False)
def load_kpis(_v: int) -> dict:
    con = db.connect()
    try:
        return analysis.kpis(con)
    finally:
        con.close()


def bar(df: pd.DataFrame, x: str, y: str, title: str = "", horizontal: bool = False, color: str = BLUE, height: int = 320,
        x_title: str | None = None, y_title: str | None = None, sort=None):
    enc_x = alt.X(x, title=x_title or x, sort=sort) if not horizontal else alt.X(y, title=y_title or y)
    enc_y = alt.Y(y, title=y_title or y) if not horizontal else alt.Y(x, title=x_title or x, sort=sort or "-x")
    return (alt.Chart(df, title=title).mark_bar(color=color, cornerRadiusEnd=3)
            .encode(x=enc_x, y=enc_y, tooltip=list(df.columns)).properties(height=height))


def line(df: pd.DataFrame, x: str, y: str | list[str], title: str = "", height: int = 300, color: str = BLUE,
         x_title: str | None = None, y_title: str = "Giá trị", percent: bool = False, legend_title: str = "Chỉ số",
         labels: dict | None = None):
    axis = alt.Axis(format="%") if percent else alt.Axis()
    if isinstance(y, str):
        return (alt.Chart(df, title=title).mark_line(color=color, point=True)
                .encode(x=alt.X(x, title=x_title or x), y=alt.Y(y, title=y_title, axis=axis), tooltip=list(df.columns))
                .properties(height=height))
    long = df.melt(x, value_vars=y, var_name="chi_so", value_name="gia_tri")
    if labels:
        long["chi_so"] = long["chi_so"].map(labels).fillna(long["chi_so"])
    return (alt.Chart(long, title=title).mark_line(point=True)
            .encode(x=alt.X(x, title=x_title or x), y=alt.Y("gia_tri", title=y_title, axis=axis),
                    color=alt.Color("chi_so", title=legend_title), tooltip=list(long.columns))
            .properties(height=height))


def show(chart):
    st.altair_chart(chart, width="stretch")


def pct(v: float) -> str:
    return f"{v * 100:.1f}%"
