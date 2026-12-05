'''
Copyright (C) 2026 Jørgen Bratvold.

Part of a GPLv3-licensed thesis implementation derived in part from
RELRAD-software by Sondre Modalsli Aaberg.

Licensed under the GNU General Public License v3.0.
See LICENSE for details.
'''

# IEEE 33-bus system with single reserve connection case study (only for testing purposes)
IEEE_33_Bus_system = {
    "path": "Extended_RELRAD/compatible_systems/IEEE_33Bus.xlsx",

    # First bus is the primary substation bus. These slack buses are used in single contingency plotting.
    "default_slack_buses": [1],

    # Base apparent power [MVA]
    "Sbase": 100,
}

# IEEE 33-bus single-RC cases
IEEE_33_Bus_single_RC_cases = [
    # name              slack_buses  Vmin [p.u.]     cap_limit [p.u.]  bess_buses    enable_bess_islanding
    ("Base-33Bus",       [1],         0.00,           1000,             {},           False),
]