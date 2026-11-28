import streamlit as st
import numpy as np
import plotly.graph_objects as go


from calculations import (
    calculate_electrical_power,
    calculate_effective_resistance_ohm,
    calculate_temperature_difference,
)
from diagnostics import evaluate_module_screening
from simulation import (
    TEC1_12706_DATASHEET,
    calculate_cold_side_heat_w,
    calculate_cop,
    calculate_hot_side_heat_w,
)

st.set_page_config(page_title="TEC1-12706 Testing & Screening Simulator", layout="wide")

st.title("TEC1-12706 Module Testing & Screening Simulator")
st.caption("Mode: Software Simulation & Diagnostic Model (No Live Hardware Connected)")

profile_key = st.sidebar.selectbox(
    "Datasheet Profile (HB TEC1-12706)",
    options=list(TEC1_12706_DATASHEET.keys()),
    index=0,
) 
preset = st.sidebar.selectbox(
    "Simulated Test Scenario",
    options=[
        "Custom (Manual Sliders)",
        "Nominal Pass (9.0 V, 3.0 A, Th=40°C, Tc=25°C)",
        "Overcurrent Warning/Fail (9.0 V, 7.2 A, Th=45°C, Tc=25°C)",
        "High Hot-Side Temp (10.0 V, 4.0 A, Th=90°C, Tc=30°C)",
        "High ΔT / Low Cooling (11.0 V, 4.5 A, Th=75°C, Tc=15°C)",
    ],
    index=0,
)

preset_defaults = {
    "Nominal Pass (9.0 V, 3.0 A, Th=40°C, Tc=25°C)": (9.0, 3.0, 40.0, 25.0),
    "Overcurrent Warning/Fail (9.0 V, 7.2 A, Th=45°C, Tc=25°C)": (9.0, 7.2, 45.0, 25.0),
    "High Hot-Side Temp (10.0 V, 4.0 A, Th=90°C, Tc=30°C)": (10.0, 4.0, 90.0, 30.0),
    "High ΔT / Low Cooling (11.0 V, 4.5 A, Th=75°C, Tc=15°C)": (11.0, 4.5, 75.0, 15.0),
    "Custom Lab Check (12.0 V, 2.5 A, Th=50°C, Tc=25°C)": (12.0, 2.5, 50.0, 25.0),
}

v_init, i_init, th_init, tc_init = preset_defaults.get(preset, (9.0, 3.0, 40.0, 25.0))

voltage_v = st.sidebar.slider("Test Voltage V (V)", min_value=0.0, max_value=18.0, value=v_init, step=0.1)
current_a = st.sidebar.slider("Test Current I (A)", min_value=0.0, max_value=8.0, value=i_init, step=0.1)
t_hot_c = st.sidebar.slider("Hot-Side Temp T_h (°C)", min_value=0.0, max_value=150.0, value=th_init, step=0.5)
t_cold_c = st.sidebar.slider("Cold-Side Temp T_c (°C)", min_value=-20.0, max_value=150.0, value=tc_init, step=0.5)

power_w = calculate_electrical_power(voltage_v, current_a)
delta_t_c = calculate_temperature_difference(t_hot_c, t_cold_c)
r_eff_ohm = calculate_effective_resistance_ohm(voltage_v, current_a)
qc_w = calculate_cold_side_heat_w(current_a, delta_t_c, profile_key=profile_key)
qh_w = calculate_hot_side_heat_w(qc_w, power_w)
cop = calculate_cop(qc_w, power_w)
screening = evaluate_module_screening(
    voltage_v=voltage_v,
    current_a=current_a,
    t_hot_c=t_hot_c,
    t_cold_c=t_cold_c,
    expected_qc_w=qc_w,
    profile_key=profile_key,
)

st.subheader("Screening Status")
st.write(f"**Status:** {screening['status']} | **Basis:** {screening['data_basis']}")
if screening["flags"]:
    for flag in screening["flags"]:
        st.warning(flag)
else:
    st.success("No fault or limit flags triggered for the current simulated test point.")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Electrical Power P", f"{power_w:.2f} W")
col2.metric("Cold-Side Heat Q_c", f"{qc_w:.2f} W")
col3.metric("Hot-Side Heat Q_h", f"{qh_w:.2f} W")
col4.metric("COP", f"{cop:.2f}" if cop is not None else "N/A")

st.caption(
    f"ΔT = {delta_t_c:.1f} °C | Effective V/I = "
    f"{f'{r_eff_ohm:.2f} Ω' if r_eff_ohm is not None else 'N/A'}"
)
st.subheader("Simulated Current Sweep: Cold-Side Heat Pumping (Qc) vs. Current (I)")
spec = TEC1_12706_DATASHEET[profile_key]
i_grid = np.linspace(0.0, spec["i_max_a"], 60)
qc_curve = [calculate_cold_side_heat_w(float(i_val), delta_t_c, profile_key=profile_key) for i_val in i_grid]

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=i_grid,
        y=qc_curve,
        mode="lines",
        name=f"Simulated Qc ({profile_key}, ΔT={delta_t_c:.1f} °C)",
    )
)
fig.add_vline(
    x=current_a,
    line_dash="dash",
    annotation_text=f"Selected I = {current_a:.1f} A",
)
fig.update_layout(
    xaxis_title="Current I (A)",
    yaxis_title="Cold-Side Heat Pumping Qc (W)",
    height=380,
)
st.plotly_chart(fig, use_container_width=True)
st.subheader("Operating Point & Datasheet Reference Summary")
summary_rows = [
    {
        "Parameter": "Test Voltage / Current",
        "Simulated Value": f"{voltage_v:.2f} V / {current_a:.2f} A",
        "Datasheet (25°C / 50°C)": "Vmax: 14.4 V / 16.4 V | Imax: 6.4 A / 6.4 A",
    },
    {
        "Parameter": "Temperatures (T_h / T_c / ΔT)",
        "Simulated Value": f"{t_hot_c:.1f} °C / {t_cold_c:.1f} °C / {delta_t_c:.1f} °C",
        "Datasheet (25°C / 50°C)": "ΔTmax: 66.0 °C / 75.0 °C (Max Temp: 138.0 °C)",
    },
    {
        "Parameter": "Thermal & Efficiency (P / Q_c / Q_h / COP)",
        "Simulated Value": (
            f"{power_w:.2f} W / {qc_w:.2f} W / {qh_w:.2f} W / "
            f"{f'{cop:.2f}' if cop is not None else 'N/A'}"
        ),
        "Datasheet (25°C / 50°C)": "Qmax: 50.0 W / 57.0 W (Simulated Model Output)",
    },
]
st.table(summary_rows)