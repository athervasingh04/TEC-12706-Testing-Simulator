def calculate_electrical_power(voltage_v: float, current_a: float) -> float:
    """Calculate DC electrical input power in watts using P = V * I."""
    if voltage_v < 0 or current_a < 0:
        raise ValueError("Voltage and current must be non-negative.")
    return voltage_v * current_a


def calculate_temperature_difference(t_hot_c: float, t_cold_c: float) -> float:
    """Calculate temperature difference in °C using delta_T = T_hot - T_cold."""
    return t_hot_c - t_cold_c


def calculate_effective_resistance_ohm(voltage_v: float, current_a: float) -> float | None:
    """Calculate V / I in ohms when current is non-zero; otherwise return None."""
    if current_a <= 0:
        return None
    return voltage_v / current_a