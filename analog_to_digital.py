def analog_to_digital(voltage, reference_voltage=5.0, resolution_bits=10):
    max_digital_value = (2 ** resolution_bits) - 1  
    if voltage < 0 or voltage > reference_voltage:
        raise ValueError("Voltage must be between 0 and reference voltage")
    digital_value = int((voltage / reference_voltage) * max_digital_value)
    return digital_value

# Example usage
print(analog_to_digital(2.5))  # Output: 511 or 512
print(analog_to_digital(5.0))  # Output: 1023
