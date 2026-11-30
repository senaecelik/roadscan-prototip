"""
HUD / kontrol paneli teması.
Fontlar sistemden gelir (internet gerekmez → sunumda çevrimdışı çalışır).
"""

import gradio as gr

_sistem = ("-apple-system", "BlinkMacSystemFont", "Helvetica Neue", "sans-serif")
_mono = ("SF Mono", "Menlo", "monospace")

TEMA = gr.themes.Base(
    primary_hue=gr.themes.colors.cyan,
    neutral_hue=gr.themes.colors.slate,
    radius_size=gr.themes.sizes.radius_sm,
    font=[gr.themes.Font(f) for f in _sistem],
    font_mono=[gr.themes.Font(f) for f in _mono],
).set(
    body_background_fill_dark="#05080d",
    body_text_color_dark="#cbd5e1",
    body_text_color_subdued_dark="#64748b",
    block_background_fill_dark="rgba(8, 15, 25, 0.85)",
    block_border_color_dark="#12303a",
    block_label_background_fill_dark="#0a1a22",
    block_label_text_color_dark="#67e8f9",
    block_title_text_color_dark="#67e8f9",
    input_background_fill_dark="#07111a",
    border_color_primary_dark="#12303a",
    button_primary_background_fill_dark="#0891b2",
    button_primary_background_fill_hover_dark="#06b6d4",
    button_primary_text_color_dark="#ecfeff",
    slider_color_dark="#22d3ee",
)
