"""Fault log of SAJ WiFi modules (log.php), decoded like the module's own log.html."""
from datetime import datetime

FAULT_BITS = (
    [33, 34, 35, 36, 37, 83, 84, 0, 38, 39, 40, 41, 42, 43, 0, 0]
    + [45, 46, 47, 48, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 81],
    list(range(1, 33)),
    list(range(50, 81)) + [82],
)

FAULT_NAMES = {
    1: "Master Relay Error",
    2: "Master EEPROM Error",
    3: "Master Temperature High Error",
    4: "Master Temperature Low Error",
    5: "Master Lost Communication M<->S",
    6: "Master GFCI Device Error",
    7: "Master DCI Device Error",
    8: "Master Current Sensor Error",
    9: "Master Phase1 Voltage High",
    10: "Master Phase1 Voltage Low",
    11: "Master Phase2 Voltage High",
    12: "Master Phase2 Voltage Low",
    13: "Master Phase3 Voltage High",
    14: "Master Phase3 Voltage Low",
    15: "Master Phase1 Voltage 10Min High",
    16: "Master Phase2 Voltage 10Min High",
    17: "Master Phase3 Voltage 10Min High",
    18: "Master Phase1 Frequency High",
    19: "Master Phase1 Frequency Low",
    20: "Master Phase2 Frequency High",
    21: "Master Phase2 Frequency Low",
    22: "Master Phase3 Frequency High",
    23: "Master Phase3 Frequency Low",
    24: "Master Phase1 No Grid Error",
    25: "Master Phase2 No Grid Error",
    26: "Master Phase3 No Grid Error",
    27: "Master GFCI Error",
    28: "Master Phase1 DCI Error",
    29: "Master Phase2 DCI Error",
    30: "Master Phase3 DCI Error",
    31: "Master ISO Error",
    32: "Master Bus Voltage Balance Error",
    33: "Master Bus Voltage High",
    34: "Master Bus Voltage Low",
    35: "Master Phase1 Current High",
    36: "Master Phase2 Current High",
    37: "Master Phase3 Current High",
    38: "Master HWBus Voltage High",
    39: "Master HWPV1 Current High",
    40: "Master HWPV2 Current High",
    41: "Master HW Phase1 Current High",
    42: "Master HW Phase2 Current High",
    43: "Master HW Phase3 Current High",
    45: "Master Fan1 Error",
    46: "Master Fan2 Error",
    47: "Master Fan3 Error",
    48: "Master Fan4 Error",
    50: "Slave Lost Communication M<->S",
    51: "Slave Phase1 Voltage Consis Error",
    52: "Slave Phase2 Voltage Consis Error",
    53: "Slave Phase3 Voltage Consis Error",
    54: "Slave Phase1 Frequency Consis Error",
    55: "Slave Phase2 Frequency Consis Error",
    56: "Slave Phase3 Frequency Consis Error",
    57: "Slave GFCI Consis Error",
    58: "Slave Phase1 DCI Consis Error",
    59: "Slave Phase2 DCI Consis Error",
    60: "Slave Phase3 DCI Consis Error",
    61: "Slave Phase1 Voltage High",
    62: "Slave Phase1 Voltage Low",
    63: "Slave Phase2 Voltage High",
    64: "Slave Phase2 Voltage Low",
    65: "Slave Phase3 Voltage High",
    66: "Slave Phase3 Voltage Low",
    67: "Slave Phase1 Frequency High",
    68: "Slave Phase1 Frequency Low",
    69: "Slave Phase2 Frequency High",
    70: "Slave Phase2 Frequency Low",
    71: "Slave Phase3 Frequency High",
    72: "Slave Phase3 Frequency Low",
    73: "Slave Phase1 No Grid Error",
    74: "Slave Phase2 No Grid Error",
    75: "Slave Phase3 No Grid Error",
    76: "Slave PV1 Voltage High Error",
    77: "Slave PV2 Voltage High Error",
    78: "Slave PV1 Current High Error",
    79: "Slave PV2 Current High Error",
    80: "Slave PV3 Voltage High Error",
    81: "Lost Communication D<->C",
    82: "Slave PV3 Current High Error",
    83: "Master Ground Error",
    84: "Master PVInput Error",
}


def decode_fault_codes(words):
    """Return the fault codes set in the three bitmask words of a log entry."""
    return sorted(
        FAULT_BITS[i][bit]
        for i, word in enumerate(words)
        for bit in range(32)
        if word >> bit & 1 and FAULT_BITS[i][bit]
    )


def describe_fault_codes(codes):
    """Return a readable description of fault codes."""
    return ", ".join(
        f"Code {code}: {FAULT_NAMES.get(code, 'Unknown error')}" for code in codes
    )


def parse_latest_fault(text):
    """Return (time, codes) of the newest log.php entry, or None if the log is empty."""
    entries = text.strip().split(";")
    if entries[0] == "e":
        raise ValueError("SAJ fault log load error")
    if entries[0] == "n" or len(entries) < 2:
        return None
    time, *words = entries[1].split(",")
    return (
        datetime.strptime(time, "%Y-%m-%d %H:%M:%S"),
        decode_fault_codes(int(w) for w in words),
    )
