
import copy
from tqdm import tqdm
import pandas as pd


from Extended_RELRAD.src.system_setup import build_network
from Extended_RELRAD.src.RELRAD import run_RELRAD

# CINELDI case studies
from Extended_RELRAD.case_studies.CINELDI_case_studies.Case_Study_I_single_RC import Case_Study_I_system, Case_Study_I_cases
from Extended_RELRAD.case_studies.CINELDI_case_studies.Case_Study_II_multiple_RC import Case_Study_II_system, Case_Study_II_cases
from Extended_RELRAD.case_studies.CINELDI_case_studies.Case_Study_III_single_RC_BESS import Case_Study_III_system, Case_Study_III_cases
from Extended_RELRAD.case_studies.CINELDI_case_studies.Case_Study_IV_multiple_RC_BESS import Case_Study_IV_system, Case_Study_IV_cases
from Extended_RELRAD.case_studies.CINELDI_case_studies.Case_Study_V_single_RC_BESS_island import Case_Study_V_system, Case_Study_V_cases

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

# ENS breakdown/contribution for multiple scenarios in a case study

def print_ENS_pie_values(system, cases, use_lambda_temp=False, case_names=None, objective="load_shed"):
    network = build_network(system["path"], use_lambda_temp=use_lambda_temp) 
    Sbase = system["Sbase"]
    comps = ["fault", "isolated", "switching", "shed"]

    for name, slack_buses, Vmin, cap_limit, bess_buses, enable_bess_islanding in cases:
        if case_names is not None and name not in set(case_names):
            continue

        ENS, breakdown, _, system_indices = run_RELRAD(
            network=network,
            slack_buses=slack_buses,
            Vmin=Vmin,
            Sbase=Sbase,
            cap_limit=cap_limit,
            BESS_buses=bess_buses,
            enable_bess_islanding=enable_bess_islanding,
            objective=objective,
        )

        totals = {c: sum(breakdown[c].values()) for c in comps}
        total = sum(totals.values())

        print(f"\n{name}")
        print(f"Total ENS = {total:.3f} MWh/yr")
        for c in comps:
            pct = 100 * totals[c] / total if total > 0 else 0.0
            print(f"{c:<10} {totals[c]:>8.3f} MWh/yr   {pct:>5.1f}%")

def run_case_study_save_ens_table(
    system,
    cases,
    filename="ens_per_lp_all_cases.csv",
    use_lambda_temp=False,
    objective="load_shed",
):
    """
    Run all cases and optionally save ENS per load point for each case.
    Returns:
        details: dict with detailed results for each case
        table: DataFrame with ENS per load point for each case
    """

    network = build_network(
        system["path"],
        use_lambda_temp=use_lambda_temp,
    )

    Sbase = system["Sbase"]

    all_cases = [
        {
            "name": name,
            "slack_buses": slack_buses,
            "Vmin": Vmin,
            "cap_limit": cap_limit,
            "BESS_buses": bess_buses,
            "enable_bess_islanding": enable_bess_islanding,
        }
        for name, slack_buses, Vmin, cap_limit, bess_buses, enable_bess_islanding in cases
    ]

    load_buses = [
        b for b in sorted(network["buses"])
        if network["buses"][b]["P"] > 1e-9
    ]

    details = {}
    table = pd.DataFrame(index=[f"LP{b + 1}" for b in load_buses])

    for sc in tqdm(
        all_cases,
        desc="Running case study",
        unit="scenario",
        ncols=100,
    ):
        name = sc["name"]

        ENS, ENS_breakdown_total, contingency_results, system_indices = run_RELRAD(
            network=network,
            slack_buses=sc["slack_buses"],
            Vmin=sc["Vmin"],
            Sbase=Sbase,
            cap_limit=sc["cap_limit"],
            BESS_buses=sc.get("BESS_buses", {}),
            enable_bess_islanding=sc.get("enable_bess_islanding", False),
            objective=objective,
        )

        details[name] = {
            "ENS_per_bus": copy.deepcopy(ENS),
            "ENS_breakdown_per_bus": copy.deepcopy(ENS_breakdown_total),
            "contingency_results": copy.deepcopy(contingency_results),
            "system_indices": copy.deepcopy(system_indices),
            "total_ENS": float(sum(ENS.values())),
            "inputs": copy.deepcopy(sc),
        }

        table[name] = [
            ENS.get(b, 0.0)
            for b in load_buses
        ]

    table.loc["Total"] = table.sum(axis=0)

    if filename is not None:
        table.to_csv(filename, index=True)
        print(f"\nSaved ENS table to: {filename}")
    else:
        print("\nENS table was not saved to file.")

    print(table.round(3))

    return details, table


if __name__ == "__main__":

    case_studies = {

        # All RBTS Bus 2 cases (only A and D shown in the thesis, but all are included here for completeness and potential future use)
        "RBTS Bus 2 case A": {
            "system": Bus_2_Case_A_system,
            "cases": Bus_2_Case_A_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 2 case B": {
            "system": Bus_2_Case_B_system,
            "cases": Bus_2_Case_B_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 2 case C": {
            "system": Bus_2_Case_C_system,
            "cases": Bus_2_Case_C_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 2 case D": {
            "system": Bus_2_Case_D_system,
            "cases": Bus_2_Case_D_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 2 case E": {
            "system": Bus_2_Case_E_system,
            "cases": Bus_2_Case_E_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 2 case F": {
            "system": Bus_2_Case_F_system,
            "cases": Bus_2_Case_F_cases,
            "objective": "load_shed",
        },


        # All CINELDI cases (Case Studies I-V) 
        "Case Study I: CINELDI single RC": {
            "system": Case_Study_I_system,
            "cases": Case_Study_I_cases,
            "objective": "cost",
        },
        "Case Study II: CINELDI with multiple RCs": {
            "system": Case_Study_II_system,
            "cases": Case_Study_II_cases,
            "objective": "cost",
        },
        "Case Study III: CINELDI with single RC and BESS": {
            "system": Case_Study_III_system,
            "cases": Case_Study_III_cases,
            "objective": "cost",
        },
        "Case Study IV: CINELDI with multiple RCs and BESS": {
            "system": Case_Study_IV_system,
            "cases": Case_Study_IV_cases,
            "objective": "cost",
        },
        "Case Study V: CINELDI with single RC and BESS, islanding contribution": {
            "system": Case_Study_V_system,
            "cases": Case_Study_V_cases,
            "objective": "cost",
        },


        # All RBTS Bus 4 cases (Not used in the thesis, but included here for completeness and potential future use)
        "RBTS Bus 4 case A": {
            "system": Bus_4_Case_A_system,
            "cases": Bus_4_Case_A_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 4 case B": {
            "system": Bus_4_Case_B_system,
            "cases": Bus_4_Case_B_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 4 case C": {
            "system": Bus_4_Case_C_system,
            "cases": Bus_4_Case_C_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 4 case D": {
            "system": Bus_4_Case_D_system,
            "cases": Bus_4_Case_D_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 4 case E": {
            "system": Bus_4_Case_E_system,
            "cases": Bus_4_Case_E_cases,
            "objective": "load_shed",
        },
        "RBTS Bus 4 case F": {
            "system": Bus_4_Case_F_system,
            "cases": Bus_4_Case_F_cases,
            "objective": "load_shed",
        },
    }

    # All case studies used in the thesis:
    # (other case studes are included in the case_studies dictionary above for completeness and
    # potential future use, but only the ones listed below were actually used in the thesis)

    #selected_case_study = "RBTS Bus 2 case A"
    #selected_case_study = "RBTS Bus 2 case D"
    #selected_case_study = "Case Study I: CINELDI single RC"
    #selected_case_study = "Case Study II: CINELDI with multiple RCs"
    #selected_case_study = "Case Study III: CINELDI with single RC and BESS"
    #selected_case_study = "Case Study IV: CINELDI with multiple RCs and BESS"
    selected_case_study = "Case Study V: CINELDI with single RC and BESS, islanding contribution"


    details, ens_table = run_case_study_save_ens_table(
    system=case_studies[selected_case_study]["system"],
    cases=case_studies[selected_case_study]["cases"],
    filename=f"Extended_RELRAD/case_studies_results/{selected_case_study}.csv",
    use_lambda_temp=False,
    objective="cost",
    )


    # ENS breakdown case study for CINELDI single RC cases
    selected_breakdown_case_study = "Case Study I: CINELDI single RC"
    print_ENS_pie_values(
        system=case_studies[selected_breakdown_case_study]["system"],
        cases=case_studies[selected_breakdown_case_study]["cases"],
        use_lambda_temp=False,
        case_names=["Base-RC62", "V095-Cap2-RC62"],
        objective=case_studies[selected_breakdown_case_study]["objective"],
    )

