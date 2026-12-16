import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="I-Beam Stress & Strain Analyzer", layout="wide")
st.title("I-Beam Maximum Stress & Strain Analyzer")
st.markdown("Educational tool for analyzing bending stress and strain in symmetric I-beams.")

# Sidebar inputs
st.sidebar.header("I-Beam Dimensions (mm)")
b = st.sidebar.number_input("Flange width b", value=150.0, min_value=10.0, step=1.0)
tf = st.sidebar.number_input("Flange height / thickness tf", value=12.0, min_value=1.0, step=0.5)
tw = st.sidebar.number_input("Web width / thickness tw", value=8.0, min_value=1.0, step=0.5)
hw = st.sidebar.number_input("Web height hw", value=276.0, min_value=10.0, step=1.0)

# Overall depth is calculated from the above
h = hw + 2 * tf
st.sidebar.write(f"**Overall depth h** = {h:.1f} mm")

st.sidebar.header("Material")
materials = {
    "A36 Steel": {"Fy": 250.0, "E": 200000.0},
    "A992 Steel": {"Fy": 345.0, "E": 200000.0},
    "6061-T6 Aluminum": {"Fy": 276.0, "E": 69000.0},
    "Custom": {"Fy": 250.0, "E": 200000.0}
}
mat_name = st.sidebar.selectbox("Select material", list(materials.keys()))
Fy = st.sidebar.number_input("Yield strength Fy (MPa)", value=float(materials[mat_name]["Fy"]), step=1.0)
E = st.sidebar.number_input("Modulus of elasticity E (MPa)", value=float(materials[mat_name]["E"]), step=100.0)

st.sidebar.header("Loading")
M = st.sidebar.number_input("Applied bending moment M (kN·m)", value=50.0, min_value=0.0, step=1.0)
allowable_factor = st.sidebar.slider("Allowable stress factor (e.g. 0.6 for ASD)", 0.4, 1.0, 0.60, 0.01)

# Calculations
A = 2 * b * tf + (h - 2 * tf) * tw                          # mm²
I = (b * h**3 - (b - tw) * (h - 2 * tf)**3) / 12            # mm⁴
c = h / 2
S = I / c                                                   # mm³
M_Nmm = M * 1e6                                             # convert kN·m to N·mm
sigma_max = M_Nmm / S if S > 0 else 0                       # MPa
strain = sigma_max / E if E > 0 else 0
sigma_allow = allowable_factor * Fy
M_allow = (sigma_allow * S) / 1e6                           # kN·m
FoS = sigma_allow / sigma_max if sigma_max > 0 else float("inf")

# Results
col1, col2, col3, col4 = st.columns(4)
col1.metric("Max Stress σ", f"{sigma_max:.1f} MPa")
col2.metric("Strain ε", f"{strain:.6f}")
col3.metric("Allowable Stress", f"{sigma_allow:.1f} MPa")
col4.metric("Factor of Safety", f"{FoS:.2f}")

st.subheader("Section Properties")
st.write(f"**Area A** = {A:.0f} mm²")
st.write(f"**Moment of Inertia I** = {I:.2e} mm⁴")
st.write(f"**Section Modulus S** = {S:.2e} mm³")
st.write(f"**Max allowable moment** = {M_allow:.1f} kN·m")

# Graphics
st.subheader("Cross-Section & Stress Distribution")

# Cross-section plot (proper I shape)
fig_section = go.Figure()

# Bottom flange
fig_section.add_trace(go.Scatter(
    x=[0, b, b, 0, 0],
    y=[0, 0, tf, tf, 0],
    fill="toself", fillcolor="steelblue",
    line=dict(color="black", width=2),
    name="Bottom flange"
))

# Top flange
fig_section.add_trace(go.Scatter(
    x=[0, b, b, 0, 0],
    y=[h - tf, h - tf, h, h, h - tf],
    fill="toself", fillcolor="steelblue",
    line=dict(color="black", width=2),
    name="Top flange"
))

# Web
fig_section.add_trace(go.Scatter(
    x=[(b - tw)/2, (b + tw)/2, (b + tw)/2, (b - tw)/2, (b - tw)/2],
    y=[tf, tf, h - tf, h - tf, tf],
    fill="toself", fillcolor="lightsteelblue",
    line=dict(color="black", width=2),
    name="Web"
))

fig_section.update_layout(
    title="I-Beam Cross-Section",
    xaxis_title="Width (mm)",
    yaxis_title="Depth (mm)",
    showlegend=False,
    width=450,
    height=550,
    yaxis=dict(scaleanchor="x", scaleratio=1),
    xaxis=dict(range=[-10, b + 10]),
    yaxis_range=[-10, h + 10]
)
st.plotly_chart(fig_section, use_container_width=False)

# Stress distribution
y_vals = np.linspace(0, h, 100)
stress = sigma_max * (1 - 2 * y_vals / h)
fig_stress = go.Figure()
fig_stress.add_trace(go.Scatter(x=stress, y=y_vals, mode="lines", line=dict(color="red", width=3),
                                name="Bending Stress"))
fig_stress.add_vline(x=0, line_dash="dash", line_color="gray")
fig_stress.update_layout(title="Bending Stress Distribution", xaxis_title="Stress (MPa)",
                         yaxis_title="Height (mm)", width=500, height=500)
st.plotly_chart(fig_stress, use_container_width=False)

st.info("Positive stress = tension (usually bottom for simply supported beam). "
        "This is a simplified elastic analysis for educational use.")

# --- Learning Features: Formula Flashcards ---
st.divider()
st.header("Learn the Formulas")

with st.expander("Area of the I-beam"):
    st.latex(r"A = 2 b t_f + h_w t_w")
    st.write("The total cross-sectional area is the area of the two flanges plus the area of the web.")

with st.expander("Moment of Inertia (parallel-axis method)"):
    st.latex(r"I = I_{\text{web}} + 2\, I_{\text{flange}}")
    st.write("Treat the I-beam as three separate rectangles. Calculate the moment of inertia of each piece about the neutral axis, then add them together.")

with st.expander("Web contribution to I"):
    st.latex(r"I_{\text{web}} = \frac{1}{12} t_w h_w^3")
    st.write("The web is centered on the neutral axis, so its own centroidal moment of inertia is used directly (the parallel-axis term is zero).")

with st.expander("Flange contribution to I"):
    st.latex(r"I_{\text{flange}} = \frac{1}{12} b t_f^3 + A_f d^2")
    st.write(r"Each flange has a small centroidal moment of inertia plus a parallel-axis term. \(A_f\) is the flange area and \(d\) is the distance from the neutral axis to the center of the flange.")

with st.expander("Maximum bending stress"):
    st.latex(r"\sigma = \frac{M c}{I}")
    st.write(r"\(M\) is the applied moment, \(c\) (or \(\bar{y}\)) is the distance from the neutral axis to the extreme fiber, and \(I\) is the moment of inertia. This gives the largest normal stress in the beam.")

with st.expander("Strain"):
    st.latex(r"\varepsilon = \frac{\sigma}{E}")
    st.write("In the elastic range, strain is stress divided by the modulus of elasticity of the material.")

with st.expander("Allowable stress"):
    st.latex(r"\sigma_{\text{allow}} = 0.6 F_y")
    st.write("A common allowable stress for bending in steel design (ASD) is 60% of the yield strength. This builds in a factor of safety.")

with st.expander("Factor of Safety"):
    st.latex(r"\text{FoS} = \frac{\sigma_{\text{allow}}}{\sigma_{\max}}")
    st.write("The factor of safety shows how much stronger the beam is than the applied loading. A value greater than 1.0 means the beam is within the allowable limit.")
How to add it
Open your GitHub repository and edit app.py.
Paste the code above at the very bottom of the file.
Commit the changes.
After Streamlit redeploys, you’ll have a “Learn the Formulas” section with expanders. Each one shows the formula in proper math notation plus a short explanation.





