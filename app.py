import streamlit as st
import os
import glob
from pathlib import Path

# --- Configuration ---
BASE_PATH = Path(__file__).parent / "deepISA_results"

# --- Page Config ---
st.set_page_config(page_title="DeepISA Explorer", layout="wide")

st.markdown("""
    <style>
    [data-testid="stImage"] img {
        max-height: 300px;
        object-fit: contain;
    }
    .stDownloadButton { text-align: center; }
    h3 { padding-top: 1rem; }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data
def get_all_cell_types():
    paths = glob.glob(os.path.join(BASE_PATH, "*/"))
    return sorted([Path(p).name for p in paths if os.path.isdir(p)])

def get_plot_themes():
    # Alphabetical order as requested
    themes = [
        "cell_specificity_t0",
        "cofactor_recruitment_t0_Mediator",
        "coop_by_dbd_t0",
        "coop_by_tf_pair_family_t0",
        "coop_score_hist_t0",
        "coop_score_intra_family_t0",
        "cooperativity_vs_importance_t0",
        "interaction_decay",
        "motif_distance_by_category_t0",
        "motif_gc_by_cooperativity_t0",
        "ppi_enrichment_t0",
        "usf_pfs_t0",
        "null"
    ]
    return sorted(themes)

st.title("🧬 DeepISA: TF Cooperativity Explorer")

# --- Sidebar ---
st.sidebar.header("Navigation")
view_mode = st.sidebar.radio("View Mode", ["Cell-Type Centric", "Reproducibility (Plot-Centric)"])

st.sidebar.divider()
show_emergence = st.sidebar.checkbox("Show Emergence (Half → One → Best)", value=False)

if not show_emergence:
    n_cols = st.sidebar.slider("Number of columns (Grid Density)", 1, 5, 3)
else:
    st.sidebar.info("💡 'Show Emergence' mode: Columns fixed to 3 (Half | One | Best)")
    n_cols = 3 # Forced for logic consistency

models = ["Analysis_half", "Analysis_one", "Analysis_best"]

# --- Helper to render images ---
def display_plot(cell, model, theme, caption=None):
    img_path = os.path.join(BASE_PATH, cell, model, "Plots", f"{theme}.png")
    if os.path.exists(img_path):
        st.image(img_path, caption=caption, width='stretch')
    else:
        st.warning(f"Missing: {model}/{theme}")

# --- View 1: Cell-Type Centric ---
if view_mode == "Cell-Type Centric":
    all_cells = get_all_cell_types()
    selected_cell = st.selectbox("Select Cell Type", all_cells)
    
    # --- New Feature: Data Download Section ---
    st.subheader(f"📥 Download Data: {selected_cell}")
    dl_cols = st.columns(2)
    for idx, csv_name in enumerate(["coop_tf_pair_t0.csv", "coop_tf_t0.csv"]):
        csv_path = os.path.join(BASE_PATH, selected_cell, "Analysis_best", "Data", csv_name)
        if os.path.exists(csv_path):
            with open(csv_path, "rb") as f:
                dl_cols[idx].download_button(
                    label=f"Download {csv_name}",
                    data=f,
                    file_name=f"{selected_cell}_{csv_name}",
                    mime="text/csv"
                )
    
    st.divider()
    themes = get_plot_themes()

    if show_emergence:
        for theme in themes:
            st.subheader(f"Theme: {theme}")
            cols = st.columns(3)
            for idx, model in enumerate(models):
                with cols[idx]:
                    display_plot(selected_cell, model, theme, caption=model.split('_')[1].upper())
            st.divider()
    else:
        for i in range(0, len(themes), n_cols):
            cols = st.columns(n_cols)
            for j, theme in enumerate(themes[i:i+n_cols]):
                with cols[j]:
                    st.caption(f"**{theme}**")
                    display_plot(selected_cell, "Analysis_best", theme)

# --- View 2: Reproducibility (Plot-Centric) ---
elif view_mode == "Reproducibility (Plot-Centric)":
    all_themes = get_plot_themes()
    selected_theme = st.selectbox("Select Plot Theme", all_themes)
    
    # --- New Feature: All Cell Types Shortcut ---
    all_cells = get_all_cell_types()
    select_all = st.checkbox("Select All Cell Types")
    
    if select_all:
        selected_cells = st.multiselect("Select Cell Types", all_cells, default=all_cells)
    else:
        selected_cells = st.multiselect("Select Cell Types", all_cells, default=all_cells[:6])

    st.divider()

    if show_emergence:
        for cell in selected_cells:
            st.subheader(f"Cell Type: {cell}")
            cols = st.columns(3)
            for idx, model in enumerate(models):
                with cols[idx]:
                    display_plot(cell, model, selected_theme, caption=model.split('_')[1].upper())
            st.divider()
    else:
        for i in range(0, len(selected_cells), n_cols):
            row_cells = selected_cells[i:i+n_cols]
            cols = st.columns(n_cols)
            for j, cell in enumerate(row_cells):
                with cols[j]:
                    st.markdown(f"**{cell}**")
                    display_plot(cell, "Analysis_best", selected_theme)