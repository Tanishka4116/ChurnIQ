import html

import plotly.graph_objects as go
import streamlit as st


NAVY = "#101A2D"
NAVY_SECONDARY = "#17243A"
TEAL = "#16B8C4"
BACKGROUND = "#F4F7FA"
WHITE = "#FFFFFF"
TEXT = "#172033"
MUTED = "#64748B"
BORDER = "#E2E8F0"
CORAL = "#B85C68"
GREEN = "#168A78"
PALETTE = [TEAL, "#4C78A8", "#8A79B8", "#E0A14B", CORAL, "#56A6A1"]


def page_heading(title, subtitle, eyebrow=None):
    if eyebrow:
        st.markdown(
            f"<div class='eyebrow'>{html.escape(eyebrow)}</div>",
            unsafe_allow_html=True,
        )
    st.markdown(f"<h1 class='page-title'>{html.escape(title)}</h1>", unsafe_allow_html=True)
    st.markdown(
        f"<p class='page-subtitle'>{html.escape(subtitle)}</p>",
        unsafe_allow_html=True,
    )


def section_heading(title, description=None):
    st.markdown(f"<h2 class='section-title'>{html.escape(title)}</h2>", unsafe_allow_html=True)
    if description:
        st.markdown(
            f"<p class='section-description'>{html.escape(description)}</p>",
            unsafe_allow_html=True,
        )


def kpi_cards(items):
    columns = st.columns(len(items))
    for column, item in zip(columns, items):
        label, value, note, color = (list(item) + [TEAL])[:4]
        safe_label = html.escape(str(label))
        safe_value = html.escape(str(value))
        safe_note = html.escape(str(note))
        with column:
            st.markdown(
                f"""
                <div class="kpi-card">
                  <div class="kpi-top">
                    <span class="kpi-label">{safe_label}</span>
                    <span class="kpi-mark" style="--mark-color:{color}"></span>
                  </div>
                  <div class="kpi-value">{safe_value}</div>
                  <div class="kpi-note">{safe_note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def style_chart(fig, height=330, show_legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=18, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=MUTED, size=12),
        hoverlabel=dict(
            bgcolor=NAVY,
            bordercolor=NAVY,
            font=dict(color=WHITE, family="Inter, sans-serif"),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color=MUTED),
        ) if show_legend else dict(visible=False),
    )
    fig.update_xaxes(
        showline=False,
        zeroline=False,
        showgrid=False,
        tickfont=dict(color=MUTED),
    )
    fig.update_yaxes(
        showline=False,
        zeroline=False,
        gridcolor="rgba(226,232,240,.85)",
        tickfont=dict(color=MUTED),
    )
    return fig


def empty_state(message):
    st.info(message)


def format_currency(value, decimals=2):
    return f"${float(value):,.{decimals}f}"


def format_percent(value, decimals=1):
    return f"{float(value):.{decimals}f}%"


def display_error(error, prefix="Unable to load this section"):
    st.error(f"{prefix}: {error}")
