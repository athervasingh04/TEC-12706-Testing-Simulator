from simulation import MODULE_SPECS, TEC1_12706_DATASHEET


def check_electrical_limits(
    voltage_v: float,
    current_a: float,
    profile_key: str = "25C",
) -> list[str]:
    """Check V and I against TEC1-12706 datasheet max ratings (simulated/test input)."""
    spec = TEC1_12706_DATASHEET[profile_key]
    flags: list[str] = []

    if voltage_v > spec["v_max_v"]:
        flags.append(f"Overvoltage: {voltage_v:.2f} V > Vmax ({spec['v_max_v']:.2f} V)")
    if current_a > spec["i_max_a"]:
        flags.append(f"Overcurrent: {current_a:.2f} A > Imax ({spec['i_max_a']:.2f} A)")
    if voltage_v < 0 or current_a < 0:
        flags.append("Negative V/I detected: check polarity or input sign")

    return flags


def evaluate_module_screening(
    voltage_v: float,
    current_a: float,
    t_hot_c: float,
    t_cold_c: float,
    expected_qc_w: float,
    profile_key: str = "25C",
) -> dict[str, object]:
    """Evaluate a simulated/manual TEC1-12706 test case and return screening status."""
    flags = check_electrical_limits(voltage_v, current_a, profile_key=profile_key)

    max_temp_c = MODULE_SPECS["max_operating_temp_c"]
    if t_hot_c >= max_temp_c or t_cold_c >= max_temp_c:
        flags.append(
            f"Thermal limit exceeded: T_hot={t_hot_c:.1f} C, T_cold={t_cold_c:.1f} C "
            f"(limit {max_temp_c:.1f} C)"
        )
    elif t_hot_c >= 80.0:
        flags.append(f"Elevated hot-side temperature: {t_hot_c:.1f} C (check heat sink/fan)")

    if t_cold_c > t_hot_c and current_a > 0:
        flags.append("Cold side warmer than hot side under active current: check thermal load/coupling")

    if current_a > 0 and expected_qc_w <= 0:
        flags.append("Net cold-side cooling <= 0 W: Joule/conduction losses exceed pumping at this operating point")

    if any("Overvoltage" in f or "Overcurrent" in f or "Thermal limit exceeded" in f for f in flags):
        status = "FAIL / LIMIT EXCEEDED"
    elif flags:
        status = "WARNING / CHECK"
    else:
        status = "PASS / NOMINAL"

    return {
        "status": status,
        "flags": flags,
        "data_basis": "Simulated / Manual Test Input (No Live Hardware)",
    }