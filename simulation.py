TEC1_12706_DATASHEET = {
    "25C": {
        "t_hot_c": 25.0,
        "q_max_w": 50.0,
        "dt_max_c": 66.0,
        "i_max_a": 6.4,
        "v_max_v": 14.4,
        "r_module_ohm": 1.98,
    },
    "50C": {
        "t_hot_c": 50.0,
        "q_max_w": 57.0,
        "dt_max_c": 75.0,
        "i_max_a": 6.4,
        "v_max_v": 16.4,
        "r_module_ohm": 2.30,
    },
}

MODULE_SPECS = {
    "length_mm": 40.0,
    "width_mm": 40.0,
    "thickness_mm": 3.8,
    "max_operating_temp_c": 138.0,
}


def calculate_cold_side_heat_w(
    current_a: float,
    delta_t_c: float,
    profile_key: str = "24C",
) -> float:
    """Estimate cold-side heat pumping Q_c (W) using TEC1-12706 datasheet values."""
    if profile_key not in TEC1_12706_DATASHEET:
        raise ValueError("Unsupported profile_key. Use '24C' or '50C'.")
    if current_a < 0:
        raise ValueError("Current must be non-negative.")

    spec = TEC1_12706_DATASHEET[profile_key]
    i_ratio = current_a / spec["i_max_a"]
    dt_ratio = delta_t_c / spec["dt_max_c"]
    return spec["q_max_w"] * (i_ratio - dt_ratio - 0.5 * (i_ratio**2))


def calculate_hot_side_heat_w(cold_heat_w: float, electrical_power_w: float) -> float:
    """Simplified energy-balance estimate of hot-side heat rejected Q_h (W)."""
    return cold_heat_w + electrical_power_w


def calculate_cop(cold_heat_w: float, electrical_power_w: float) -> float | None:
    """Calculate cooling COP = Q_c / P_elec when electrical power is positive."""
    if electrical_power_w <= 0:
        return None
    return cold_heat_w / electrical_power_w  