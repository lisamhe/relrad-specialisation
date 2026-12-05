import pandas as pd
import copy
from tqdm import tqdm
from Extended_RELRAD.src.RELRAD import run_RELRAD

from Extended_RELRAD.src.system_setup import build_network

# RBTS Bus 2 case studies
from Extended_RELRAD.case_studies.RBTS_Bus_2_case_studies.Bus_2_Case_A import Bus_2_Case_A_system, Bus_2_Case_A_cases
from Extended_RELRAD.case_studies.RBTS_Bus_2_case_studies.Bus_2_Case_B import Bus_2_Case_B_system, Bus_2_Case_B_cases
from Extended_RELRAD.case_studies.RBTS_Bus_2_case_studies.Bus_2_Case_C import Bus_2_Case_C_system, Bus_2_Case_C_cases
from Extended_RELRAD.case_studies.RBTS_Bus_2_case_studies.Bus_2_Case_D import Bus_2_Case_D_system, Bus_2_Case_D_cases
from Extended_RELRAD.case_studies.RBTS_Bus_2_case_studies.Bus_2_Case_E import Bus_2_Case_E_system, Bus_2_Case_E_cases
from Extended_RELRAD.case_studies.RBTS_Bus_2_case_studies.Bus_2_Case_F import Bus_2_Case_F_system, Bus_2_Case_F_cases

# RBTS Bus 4 case studies
from Extended_RELRAD.case_studies.RBTS_Bus_4_case_studies.Bus_4_Case_A import Bus_4_Case_A_system, Bus_4_Case_A_cases
from Extended_RELRAD.case_studies.RBTS_Bus_4_case_studies.Bus_4_Case_B import Bus_4_Case_B_system, Bus_4_Case_B_cases
from Extended_RELRAD.case_studies.RBTS_Bus_4_case_studies.Bus_4_Case_C import Bus_4_Case_C_system, Bus_4_Case_C_cases
from Extended_RELRAD.case_studies.RBTS_Bus_4_case_studies.Bus_4_Case_D import Bus_4_Case_D_system, Bus_4_Case_D_cases
from Extended_RELRAD.case_studies.RBTS_Bus_4_case_studies.Bus_4_Case_E import Bus_4_Case_E_system, Bus_4_Case_E_cases
from Extended_RELRAD.case_studies.RBTS_Bus_4_case_studies.Bus_4_Case_F import Bus_4_Case_F_system, Bus_4_Case_F_cases

'''
Copyright (C) 2026 Jørgen Bratvold.

Part of a GPLv3-licensed thesis implementation derived in part from
RELRAD-software by Sondre Modalsli Aaberg.

Licensed under the GNU General Public License v3.0.
See LICENSE for details.
'''

def run_RBTS_case_studies_save_system_indices_table(
    systems_by_case,
    cases_by_case,
    filename="rbts_base_cases_system_indices.csv",
    use_lambda_temp=False,
    objective="load_shed",
):
    """
    Run RBTS base cases A to F and save a csv table with only system indices.

    """

    rows = []

    for case_label, system in tqdm(
        systems_by_case.items(),
        desc="Running RBTS base cases",
        unit="case",
        ncols=100,
    ):
        network = build_network(
            system["path"],
            use_lambda_temp=use_lambda_temp,
        )

        Sbase = system["Sbase"]

        base_cases = [
            c for c in cases_by_case[case_label]
            if c[0].lower().startswith("base")
        ]

        if len(base_cases) != 1:
            raise ValueError(
                f"Found {len(base_cases)} Base-cases for case {case_label}: "
                f"{[c[0] for c in base_cases]}"
            )

        _, slack_buses, Vmin, cap_limit, bess_buses, enable_bess_islanding = base_cases[0]

        scenario_name = f"Base-{case_label}"

        _, _, _, system_indices = run_RELRAD(
            network=network,
            slack_buses=slack_buses,
            Vmin=Vmin,
            Sbase=Sbase,
            cap_limit=cap_limit,
            BESS_buses=bess_buses,
            enable_bess_islanding=enable_bess_islanding,
            objective=objective,
        )

        rows.append({
            "Case": scenario_name,
            "ENS [MWh/year]": system_indices["ENS [MWh/year]"],
            "SAIFI [interruptions/customer/year]": system_indices["SAIFI [interruptions/customer/year]"],
            "SAIDI [hours/customer/year]": system_indices["SAIDI [hours/customer/year]"],
            "CAIDI [hours/interruption]": system_indices["CAIDI [hours/interruption]"],
        })

    table = pd.DataFrame(rows).set_index("Case")

    table.to_csv(filename, index=True)

    print(f"\nSaved system indices table to: {filename}")
    print(table.round(4))


if __name__ == "__main__":

    systems_by_case = {
        "A": Bus_2_Case_A_system,
        "B": Bus_2_Case_B_system,
        "C": Bus_2_Case_C_system,
        "D": Bus_2_Case_D_system,
        "E": Bus_2_Case_E_system,
        "F": Bus_2_Case_F_system,
        }

    cases_by_case = {
        "A": Bus_2_Case_A_cases,
        "B": Bus_2_Case_B_cases,
        "C": Bus_2_Case_C_cases,
        "D": Bus_2_Case_D_cases,
        "E": Bus_2_Case_E_cases,
        "F": Bus_2_Case_F_cases,
    }

    run_RBTS_case_studies_save_system_indices_table(
    systems_by_case=systems_by_case,
    cases_by_case=cases_by_case,
    filename="Extended_RELRAD/case_studies_results/RBTS_Bus_2_Case_Studies.csv",
    use_lambda_temp=False,
    objective="load_shed"
    )


    # RBTS Bus 4 case studies
    systems_by_case = {
        "A": Bus_4_Case_A_system,
        "B": Bus_4_Case_B_system,
        "C": Bus_4_Case_C_system,
        "D": Bus_4_Case_D_system,
        "E": Bus_4_Case_E_system,
        "F": Bus_4_Case_F_system,
    }

    cases_by_case = {
        "A": Bus_4_Case_A_cases,
        "B": Bus_4_Case_B_cases,
        "C": Bus_4_Case_C_cases,
        "D": Bus_4_Case_D_cases,
        "E": Bus_4_Case_E_cases,
        "F": Bus_4_Case_F_cases,
    }

    run_RBTS_case_studies_save_system_indices_table(
    systems_by_case=systems_by_case,
    cases_by_case=cases_by_case,
    filename="Extended_RELRAD/case_studies_results/RBTS_Bus_4_Case_Studies.csv",
    use_lambda_temp=False,
    objective="load_shed"
    )

