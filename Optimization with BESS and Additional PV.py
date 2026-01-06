#this code is for doing the planning considering the battery. 

import pyomo.environ as pyo
import pandas as pd
import os
import json
import time


# Set the specific combination to evaluate
pv_capacity = 0.8  # PV size in MW 
battery_capacity = 1  # Battery Power in MW

Path = r"C:\University\Best Estimate\Code\config_conference.json"

# Load configuration file
with open(Path, 'r') as f:
    config = json.load(f)
    
# Get optimization parameters
optimization_params = config["optimization_parameters"]
Efficiency = optimization_params["Efficiency"]
SoC_bounds = optimization_params["SoC_bounds"]

# Constants and parameters
financial_parameters = config["financial_parameters"]
years = financial_parameters["Planning years"]
USD_CAD_Rate = financial_parameters["USD_CAD_Rate"]
real_discount_rate = financial_parameters["interest_rate"]
inflation_rate = financial_parameters["inflation_rate"]
discount_rate = (1 + inflation_rate)*(1+real_discount_rate)-1
pv_battery_costs = config["pv_battery_costs"]
# Costs
OM_Cost_per_MW_Battery = pv_battery_costs["OM_Cost_per_MW_Battery"] * USD_CAD_Rate
OM_Cost_per_MW_PV = pv_battery_costs["OM_Cost_per_MW_PV"] * USD_CAD_Rate
Battery_Capital_Cost = pv_battery_costs["Battery_Capital_Cost"] * USD_CAD_Rate
PV_Capital_Cost = pv_battery_costs["PV_Capital_Cost"] * USD_CAD_Rate

# Define 8 scenarios
scenarios = [f"S{i}" for i in range(1, 9)]

# Create 8 paths - each path corresponds to one scenario
# Each scenario will be applied consistently across all years
paths = {}
for i in range(1, 9):
    scenario = f"S{i}"
    paths[i] = {year: scenario for year in years}

# Each path has equal probability of 1/8
path_probabilities = {i: 1/8 for i in range(1, 9)}

# Load input data
df = pd.read_excel(r"C:\University\Best Estimate\Conference\Downsampled Files\Downsampled_Input to the Optimization.xlsx")
df_scenarios = pd.read_excel(r"C:\University\Best Estimate\Conference\Downsampled Files\Downsampled_Scenarios.xlsx")


# Load historical peaks for initial pratchet values
historical_peaks_df = pd.read_excel(r"C:\University\Best Estimate\Conference\Downsampled Files\Downsampled_Daily_peak.xlsx")
historical_peaks = historical_peaks_df["Daily_Peak"].tolist()

# Time parameters
hours_in_year = 1752
hours_per_day = 24
days_in_year = 73



def get_parameter_value(parameter, year, scenario, hour_idx):
    """Get parameter value for a specific year, scenario, and hour"""
    
    idx = hour_idx 

    # Check for index out of bounds before accessing
    if idx > len(df_scenarios) or idx <= 0:
        print(f"Warning: Index {idx} is out of bounds for data with length {len(df_scenarios)}, hour_idx={hour_idx})")
        return 0

    if parameter == "load":
        # Load is scenario-dependent
        column_name = f"{scenario}_Load in MWh in {year}"
        if column_name in df_scenarios.columns:
            value = df_scenarios[column_name].iloc[idx-1]
            # Check for NaN or unusual values
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df_scenarios. Available columns: {', '.join(df_scenarios.columns[:5])}...")
            return 0
        
    elif parameter == "pv":
        # PV is not scenario-dependent now, comes from the main dataframe
        column_name = f"PV Generation in MW in {year}"
        if column_name in df.columns:
            value = df[column_name].iloc[idx-1]
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df. Available columns: {', '.join(df.columns[:5])}...")
            return 0
        
    elif parameter == "electricity_price":
        # Electricity price is scenario-dependent
        column_name = f"{scenario}_Electricity Price in $/MWh in {year}"
        if column_name in df_scenarios.columns:
            value = df_scenarios[column_name].iloc[idx-1]
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df_scenarios. Available columns: {', '.join(df_scenarios.columns[:5])}...")
            return 0
        
    elif parameter == "onpeak":
        column_name = f"On-Peak in {year}"
        if column_name in df.columns:
            value = df[column_name].iloc[idx-1]
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df. Available columns: {', '.join(df.columns[:5])}...")
            return 0
        
    elif parameter == "offpeak":
        column_name = f"Off-Peak in {year}"
        if column_name in df.columns:
            value = df[column_name].iloc[idx-1]
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df. Available columns: {', '.join(df.columns[:5])}...")
            return 0
        
    elif parameter == "pmax":
        column_name = f"Max CHP Output in MW in {year}"
        if column_name in df.columns:
            value = df[column_name].iloc[idx-1]
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df. Available columns: {', '.join(df.columns[:5])}...")
            return 0
        
    elif parameter == "pmin":
        column_name = f"Min CHP Output in MW in {year}"
        if column_name in df.columns:
            value = df[column_name].iloc[idx-1]
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df. Available columns: {', '.join(df.columns[:5])}...")
            return 0
        
    elif parameter == "chp_cost":
        # CHP cost is scenario-dependent
        column_name = f"{scenario}_CHP Cost in $/MWh in {year}"
        if column_name in df_scenarios.columns:
            value = df_scenarios[column_name].iloc[idx-1]
            if pd.isna(value):
                print(f"Warning: NaN value found for '{column_name}' at index {idx}. Returning 0.")
                return 0
            return value
        else:
            print(f"Column '{column_name}' is missing in df_scenarios. Available columns: {', '.join(df_scenarios.columns[:5])}...")
            return 0
        
    print(f"Parameter '{parameter}' not recognized. Valid parameters are: load, pv, electricity_price, onpeak, offpeak, pmax, pmin, chp_cost. Returning 0.")
    return 0  # Default if parameter not found

def run_daily_optimization(day_in_year, year, scenario, initial_states, pratchet_value, path, year_idx):
    # Print optimization status for this day
    if day_in_year % 30 == 0:
        print(f"    Optimizing Day {day_in_year} of Year {year} (Scenario {scenario}), Pratchet: {pratchet_value:.3f} MW")
    print(initial_states)
    # Create the model for this day
    model = pyo.ConcreteModel()
    
    # Index sets
    model.Hours = pyo.RangeSet(1, 24)  # 24 hours in a day
    
    # Base hour index for this day in the year
    base_hour = (day_in_year - 1) * 24 + 1
    
    # Binary Variables
    model.Sell = pyo.Var(model.Hours, within=pyo.Binary)
    model.Buy = pyo.Var(model.Hours, within=pyo.Binary)
    model.CHP_on = pyo.Var(model.Hours, within=pyo.Binary)
    model.PD = pyo.Var(model.Hours, within=pyo.Binary)  # For peak detection
    model.BD = pyo.Var(within=pyo.Binary)  # Binary variable for billing demand selection
    
    # Continuous Variables
    model.CHP_generation = pyo.Var(model.Hours, within=pyo.NonNegativeReals)
    model.Psell = pyo.Var(model.Hours, within=pyo.NonNegativeReals)
    model.Pbuy = pyo.Var(model.Hours, within=pyo.NonNegativeReals)
    model.V = pyo.Var(within=pyo.NonNegativeReals)  # Daily peak power
    model.BillingDemand = pyo.Var(within=pyo.NonNegativeReals)
    model.Buying_Charge_Daily = pyo.Var(within=pyo.NonNegativeReals)
    model.Buying_Charge_Hourly = pyo.Var(model.Hours, within=pyo.NonNegativeReals)
    
    # Battery Variables
    model.Pcharged = pyo.Var(model.Hours, bounds = (0,battery_capacity))
    model.Pdischarged = pyo.Var(model.Hours, bounds = (0,battery_capacity))
    model.SoC = pyo.Var(model.Hours, bounds = SoC_bounds)
    model.I1 = pyo.Var(model.Hours, within=pyo.Binary)
    model.I2 = pyo.Var(model.Hours, within=pyo.Binary)
    
    # Parameters
    model.Battery_Energy = pyo.Param(initialize = 4 * battery_capacity)  # 4-hour battery
    model.Initial_CHP_generation = pyo.Param(initialize=initial_states["CHP_generation"])
    model.Initial_CHP_state = pyo.Param(initialize=initial_states["CHP_on"])
    model.Remaining_Up_Time = pyo.Param(initialize=initial_states["Remaining_Up_Time"])
    model.Remaining_Down_Time = pyo.Param(initialize=initial_states["Remaining_Down_Time"])
    model.Initial_SoC = pyo.Param(initialize=initial_states["SoC"])
    model.max_off_hours = pyo.Param(initialize = optimization_params["Daily_off_limit"])
    model.Big_M = pyo.Param(initialize = optimization_params["Big_M_Battery"])
    #print(pyo.value(model.Big_M))
    model.Rampup_Rate = pyo.Param(initialize = optimization_params["Rampup_Rate"])
    model.Rampup_Down = pyo.Param(initialize = optimization_params["Rampdown_Rate"])
    model.min_up_time = pyo.Param(initialize = optimization_params["min_up_time"])
    model.min_down_time = pyo.Param(initialize  = optimization_params["min_down_time"])
    model.Pbuy_limit = pyo.Param(initialize  = optimization_params["Pbuy_limit"])
    model.Psell_limit = pyo.Param(initialize  = optimization_params["Psell_limit"])
    model.Service_Charge = pyo.Param(initialize  = optimization_params["Service_Charge"])
    model.Facilities_Charge = pyo.Param(initialize  = optimization_params["Facilities_Charge"])
    model.Non_Ratcheted_Demand_Charge = pyo.Param(initialize  = optimization_params["Non_Ratcheted_Demand_Charge"])
    model.Demand_Charge = pyo.Param(initialize  = optimization_params["Demand_Charge"])
    model.Variable_Charge_On_Peak = pyo.Param(initialize  = optimization_params["Variable_Charge_On_Peak"])
    model.Variable_Charge_Off_Peak = pyo.Param(initialize  = optimization_params["Variable_Charge_Off_Peak"])
    model.Local_Access_Fees = pyo.Param(initialize  = optimization_params["Local_Access_Fees"])

    # Changed from Pratchert to Pratchet for consistency
    model.Pratchet = pyo.Param(initialize = pratchet_value)
    
    # Trading constraints
    def no_buy_sell_rule(m, h):
        return m.Sell[h] + m.Buy[h] <= 1
    model.no_buy_sell = pyo.Constraint(model.Hours, rule=no_buy_sell_rule)
    
    def buying_constraint_rule(m, h):
        return m.Pbuy[h] <= m.Buy[h] * m.Pbuy_limit
    model.buying_constraint = pyo.Constraint(model.Hours, rule=buying_constraint_rule)
    
    def selling_constraint_rule(m, h):
        return m.Psell[h] <= m.Sell[h] * m.Psell_limit
    model.selling_constraint = pyo.Constraint(model.Hours, rule=selling_constraint_rule)

    # CHP constraints
    # CHP Lower Bound
    def chp_lower_bound_rule(m, h):
        hour_idx = base_hour + h - 1
        pmin_val = get_parameter_value("pmin", year, scenario, hour_idx)
        return m.CHP_generation[h] >= pmin_val * m.CHP_on[h]
    model.chp_lower_bound = pyo.Constraint(model.Hours, rule=chp_lower_bound_rule)

    # CHP Upper Bound
    def chp_upper_bound_rule(m, h):
        hour_idx = base_hour + h - 1
        pmax_val = get_parameter_value("pmax", year, scenario, hour_idx)
        return m.CHP_generation[h] <= pmax_val * m.CHP_on[h]
    model.chp_upper_bound = pyo.Constraint(model.Hours, rule=chp_upper_bound_rule)

    # CHP Rampup Rate
    def chp_increase_limit_rule(m, h):
        if h == 1:
            return m.CHP_generation[h] - m.Initial_CHP_generation <= m.Rampup_Rate
        else:
            return m.CHP_generation[h] - m.CHP_generation[h-1] <= m.Rampup_Rate
    model.chp_increase_limit = pyo.Constraint(model.Hours, rule=chp_increase_limit_rule)

    # CHP Rampdown Rate
    def chp_decrease_limit_rule(m, h):
        if h == 1:
            return m.Initial_CHP_generation - m.CHP_generation[h] <= m.Rampup_Down
        else:
            return m.CHP_generation[h-1] - m.CHP_generation[h] <= m.Rampup_Down
    model.chp_decrease_limit = pyo.Constraint(model.Hours, rule=chp_decrease_limit_rule)

    # CHP off-limit
    def chp_off_limit_rule(m):
        return sum(1 - m.CHP_on[h] for h in m.Hours) <= m.max_off_hours
    model.chp_off_limit = pyo.Constraint(rule=chp_off_limit_rule)

    # Min uptime constraints
    def min_up_time_rule(m, h):
        min_up_time = pyo.value(m.min_up_time)
        Remaining_Up_Time = pyo.value(m.Remaining_Up_Time)
        
        if h == 1:
            if Remaining_Up_Time == 0:
                return pyo.Constraint.Skip
            else:
                # For first hour of day, check if we need to continue being on from previous day
                if Remaining_Up_Time >= 1:
                    # Calculate how many hours we need to stay on
                    remaining_hours = Remaining_Up_Time
                    return sum(m.CHP_on[i] for i in range(1, remaining_hours + 1)) >= Remaining_Up_Time
                else:
                    return pyo.Constraint.Skip
        elif h > 1 and h <= (24 - min_up_time + 1):
            # Normal case during the day
            return sum(m.CHP_on[i] for i in range(h, min(h + min_up_time, 25))) >= min_up_time * (m.CHP_on[h] - m.CHP_on[h-1])
        else:
            # End of day case
            remaining_hours = 24 - h + 1
            return sum(m.CHP_on[i] for i in range(h, 25)) >= remaining_hours * (m.CHP_on[h] - m.CHP_on[h-1])
    model.min_up_time_constraint = pyo.Constraint(model.Hours, rule=min_up_time_rule)

    # Min downtime constraints
    def min_down_time_rule(m, h):
        min_down_time = pyo.value(m.min_down_time)
        Remaining_Down_Time = pyo.value(m.Remaining_Down_Time)
        
        if h == 1:
            if Remaining_Down_Time == 0:
                return pyo.Constraint.Skip
            else:
                # For first hour of day, check if we need to continue being off from previous day
                if Remaining_Down_Time >= 1:
                    # Calculate how many hours we need to stay off
                    remaining_hours = Remaining_Down_Time
                    return sum(1 - m.CHP_on[i] for i in range(1, remaining_hours + 1)) >= Remaining_Down_Time
                else:
                    return pyo.Constraint.Skip
        elif h > 1 and h <= (24 - min_down_time + 1):
            # Normal case during the day
            return sum(1 - m.CHP_on[i] for i in range(h, min(h + min_down_time, 25))) >= min_down_time * (m.CHP_on[h-1] - m.CHP_on[h])
        else:
            # End of day case
            remaining_hours = 24 - h + 1
            return sum(1 - m.CHP_on[i] for i in range(h, 25)) >= remaining_hours * (m.CHP_on[h-1] - m.CHP_on[h])  
    model.min_down_time_constraint = pyo.Constraint(model.Hours, rule=min_down_time_rule)

    # Battery constraints
    def battery_operation_rule(m, h):
        return m.I1[h] + m.I2[h] <= 1
    model.battery_operation = pyo.Constraint(model.Hours, rule=battery_operation_rule)
    
    def pcharged_limit_rule(m, h):
        return m.Pcharged[h] <= m.I1[h] * battery_capacity
    model.pcharged_limit = pyo.Constraint(model.Hours, rule=pcharged_limit_rule)
    
    def pdischarged_limit_rule(m, h):
        return m.Pdischarged[h] <= m.I2[h] * battery_capacity
    model.pdischarged_limit = pyo.Constraint(model.Hours, rule=pdischarged_limit_rule)

    # SoC Update
    def soc_update_rule(m, h):
        if h == 1:
            return m.SoC[h] == m.Initial_SoC + (Efficiency * m.Pcharged[h]/(m.Battery_Energy) - 
                                                 m.Pdischarged[h] / Efficiency/(m.Battery_Energy))
        else:
            return m.SoC[h] == m.SoC[h-1] + (Efficiency * m.Pcharged[h]/(m.Battery_Energy) - 
                                              m.Pdischarged[h] / Efficiency/(m.Battery_Energy))
    model.soc_update = pyo.Constraint(model.Hours, rule=soc_update_rule)
    
    # Supply-demand balance with PV scaling
    def supply_demand_balance_rule(m, h):
        hour_idx = base_hour + h - 1
        
        # Get load value for the current hour
        load_val = get_parameter_value("load", year, scenario, hour_idx)
        
        # Get PV value for the current hour (scaled)
        base_pv_val = get_parameter_value("pv", year, scenario, hour_idx)
        base_pv_capacity = 0.4  # Base capacity in MW. This code iterates over different values for PV. So, each time a multiplier is multiplied to the base pv.
        scaling_factor = pv_capacity / base_pv_capacity
        scaled_pv_val = base_pv_val * scaling_factor
        
        # Supply-demand balance equation
        return (load_val + m.Psell[h] + m.Pcharged[h]) == \
               (scaled_pv_val + m.CHP_generation[h] + m.Pdischarged[h] + m.Pbuy[h])
    model.supply_demand_balance = pyo.Constraint(model.Hours, rule=supply_demand_balance_rule)

    # Billing constraints
    # Ensure V is greater than or equal to all hourly buys
    def peak_selection_rule1(m, h):
        return m.V >= m.Pbuy[h]
    model.peak_selection1 = pyo.Constraint(model.Hours, rule=peak_selection_rule1)
    
    # Ensure V is exactly equal to at least one hourly buy (the maximum one)
    def binary_peak_rule(m):
        return sum(m.PD[h] for h in m.Hours) == 1
    model.binary_peak = pyo.Constraint(rule=binary_peak_rule)
    
    def peak_selection_rule2(m, h):
        return m.V <= m.Pbuy[h] + (1-m.PD[h]) * model.Big_M 
    model.peak_selection2 = pyo.Constraint(model.Hours, rule=peak_selection_rule2)
    
    # Billing demand calculations
    def billing_demand_rule1(m):
        return m.BillingDemand >= m.V
    model.billing_demand1 = pyo.Constraint(rule=billing_demand_rule1)
    
    def billing_demand_rule2(m):
        # Changed from Pratchert to Pratchet for consistency
        return m.BillingDemand >= m.Pratchet
    model.billing_demand2 = pyo.Constraint(rule=billing_demand_rule2)
    
    def billing_demand_rule3(m):
        return m.BillingDemand <= m.V + (1-m.BD) * model.Big_M 
    model.billing_demand3 = pyo.Constraint(rule=billing_demand_rule3)
    
    def billing_demand_rule4(m):
        # Changed from Pratchert to Pratchet for consistency
        return m.BillingDemand <= m.Pratchet + m.BD * model.Big_M 
    model.billing_demand4 = pyo.Constraint(rule=billing_demand_rule4)

    # Hourly Buying charge calculations
    def buying_charge_hourly_rule(m, h):
        hour_idx = base_hour + h - 1
        pool_price_val = get_parameter_value("electricity_price", year, scenario, hour_idx)
        onpeak_val = get_parameter_value("onpeak", year, scenario, hour_idx)
        offpeak_val = get_parameter_value("offpeak", year, scenario, hour_idx)
        
        return m.Buying_Charge_Hourly[h] == (
            m.Pbuy[h] * pool_price_val +
            (model.Service_Charge / 24) +
            m.Pbuy[h] * model.Variable_Charge_On_Peak * onpeak_val +
            m.Pbuy[h] * model.Variable_Charge_Off_Peak * offpeak_val +
            m.Pbuy[h] * model.Local_Access_Fees
        )
    model.buying_charge_hourly = pyo.Constraint(model.Hours, rule=buying_charge_hourly_rule)

    # Daily Buying charge calculations
    def buying_charge_daily_rule(m):
        return m.Buying_Charge_Daily == (
            m.BillingDemand * model.Facilities_Charge +
            m.V * model.Non_Ratcheted_Demand_Charge +
            m.BillingDemand * model.Demand_Charge
        )
    model.buying_charge_daily = pyo.Constraint(rule=buying_charge_daily_rule)

    # Objective function (minimize costs for this day) - MODIFIED to apply NPV and probability
    def objective_rule(m):
        # Calculate yearly discount factor
        yearly_discount_factor = 1 / ((1 + discount_rate) ** year_idx)
        
        # Get the scenario probability
        scenario_prob = path_probabilities[path]
        
        # O&M costs (proportional to a day)
        # Need to calculate scaled_pv_val for each hour similar to supply-demand balance constraint
        om_cost_base_pv = sum(
            get_parameter_value("pv", year, scenario, base_hour + h - 1) * (pv_capacity / 0.4) * OM_Cost_per_MW_PV
            for h in m.Hours
        )
        om_cost_base_battery = OM_Cost_per_MW_Battery/365 # devision by 5 and devision by 73 for downsampling and breaking the cost into 73 equal parts.
        # this battery cost has to be mutiplied by battery capacity which is missing hear. So, in a separate code, "BESS O&M Adjustment", this issue is handled.
        om_cost_base = om_cost_base_pv + om_cost_base_battery
        # Apply discount and probability to O&M cost
        om_cost = om_cost_base * yearly_discount_factor * scenario_prob
        
        # CHP generation cost - apply discount and probability to each hour's cost
        chp_cost_base = sum(
            m.CHP_generation[h] * get_parameter_value("chp_cost", year, scenario, base_hour + h - 1)
            for h in m.Hours
        )
        chp_cost = chp_cost_base * yearly_discount_factor * scenario_prob
        
        # Grid costs - apply discount and probability to hourly costs
        hourly_grid_cost_base = sum(m.Buying_Charge_Hourly[h] for h in m.Hours)
        hourly_grid_cost = hourly_grid_cost_base * yearly_discount_factor * scenario_prob

        # Revenue - apply discount and probability to hourly revenue
        revenue_base = sum( m.Psell[h] * get_parameter_value("electricity_price", year, scenario, base_hour + h - 1) for h in m.Hours)
        revenue = revenue_base * yearly_discount_factor * scenario_prob

        # Apply discount and probability to daily grid cost
        daily_grid_cost_base = m.Buying_Charge_Daily
        daily_grid_cost = daily_grid_cost_base * yearly_discount_factor * scenario_prob
        
        # Total cost for this day - sum of already discounted and weighted components
        daily_cost = om_cost + chp_cost + hourly_grid_cost + daily_grid_cost - revenue
        
        return daily_cost
    
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    
    # Solve the model
    solver = pyo.SolverFactory('cplex')

    try:
        # Track solve time
        start_time = time.time()
        results = solver.solve(model, tee=False)
        solve_time = time.time() - start_time
        
        status_str = f"Day {day_in_year} - Solver status: {results.solver.status}, Termination condition: {results.solver.termination_condition}, Time: {solve_time:.2f}s"
        print(status_str)
        
        if (results.solver.status == pyo.SolverStatus.ok and 
            (results.solver.termination_condition == pyo.TerminationCondition.optimal or
             results.solver.termination_condition == pyo.TerminationCondition.feasible)):
            
            # Extract peak power value
            peak_power = pyo.value(model.V)
            billing_demand = pyo.value(model.BillingDemand)
            
            # Calculate operational costs for this day
            # Get the objective value directly instead of recalculating - this is already discounted and probability-weighted
            operational_costs = pyo.value(model.objective)
            
            # Count consecutive ON/OFF periods from the last hours to determine remaining time
            last_hour_chp_state = pyo.value(model.CHP_on[24])
            final_up_time = 0
            final_down_time = 0
            
            # Determine remaining up/down times
            if last_hour_chp_state == 1:  # CHP is ON at the end of the day
                # Count how many consecutive hours it's been ON
                h = 24
                while h >= 1 and pyo.value(model.CHP_on[h]) == 1:
                    final_up_time += 1
                    h -= 1
                
                # If we've been ON for less than min_up_time, we need to stay ON
                remaining_up_time = max(0, pyo.value(model.min_up_time) - final_up_time)
                remaining_down_time = 0
            else:  # CHP is OFF at the end of the day
                # Count how many consecutive hours it's been OFF
                h = 24
                while h >= 1 and pyo.value(model.CHP_on[h]) == 0:
                    final_down_time += 1
                    h -= 1
                
                # If we've been OFF for less than min_down_time, we need to stay OFF
                remaining_down_time = max(0, pyo.value(model.min_down_time) - final_down_time)
                remaining_up_time = 0

            
            hourly_grid_costs = [pyo.value(model.Buying_Charge_Hourly[h]) for h in model.Hours]
            daily_grid_cost = pyo.value(model.Buying_Charge_Daily)
            
            # Prepare final states for next day
            final_states = {
                "CHP_on": last_hour_chp_state,
                "CHP_generation": pyo.value(model.CHP_generation[24]),
                "SoC": pyo.value(model.SoC[24]),
                "Remaining_Up_Time": remaining_up_time,
                "Remaining_Down_Time": remaining_down_time
            }
            
            # Prepare hourly operational data
            hourly_data = {
                "CHP_generation": [pyo.value(model.CHP_generation[h]) for h in model.Hours],
                "Pbuy": [pyo.value(model.Pbuy[h]) for h in model.Hours],
                "Psell": [pyo.value(model.Psell[h]) for h in model.Hours],
                "SoC": [pyo.value(model.SoC[h]) for h in model.Hours],
                "Pcharged": [pyo.value(model.Pcharged[h]) for h in model.Hours],
                "Pdischarged": [pyo.value(model.Pdischarged[h]) for h in model.Hours]
            }
            
            # Print results every 30 days or at the end of optimization
            if day_in_year % 30 == 0 or day_in_year == days_in_year:
                print(f"      Peak Power: {peak_power:.3f} MW, Daily Cost: ${operational_costs:.2f}")
            
            return peak_power, operational_costs, final_states, hourly_data, hourly_grid_costs, daily_grid_cost,billing_demand
        
        # in case the solver gets infeasible, this else handles it. 
        else: 
             
            print(f"OPTIMIZATION FAILED: {status_str}")
            if hasattr(results.solver, 'message') and results.solver.message:
                print(f"Solver message: {results.solver.message}")
            
            # Return zero values and keep the initial states for failed optimizations
            hourly_grid_costs = [0.0 for _ in range(24)]
            daily_grid_cost = 0.0
            billing_demand = 0
            peak_power = 0.0
            operational_costs = 0.0
            final_states = initial_states.copy()
            hourly_data = {
                "CHP_generation": [0.0 for _ in range(24)],
                "Pbuy": [0.0 for _ in range(24)],
                "Psell": [0.0 for _ in range(24)],
                "SoC": [initial_states["SoC"] for _ in range(24)],
                "Pcharged": [0.0 for _ in range(24)],
                "Pdischarged": [0.0 for _ in range(24)]
            }
            
            return peak_power, operational_costs, final_states, hourly_data, hourly_grid_costs, daily_grid_cost,billing_demand
        
    # this exception is for when solver caanot find the solution due to other issues, like runtime, memory issues, etc.
    except Exception as e:
        print(f"EXCEPTION during optimization for day {day_in_year}, year {year}, scenario {scenario}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Return zeros for error cases too, and pass through the states
        hourly_grid_costs = [0.0 for _ in range(24)]
        daily_grid_cost = 0.0
        billing_demand = 0
        peak_power = 0.0
        operational_costs = 0.0
        final_states = initial_states.copy()
        hourly_data = {
            "CHP_generation": [0.0 for _ in range(24)],
            "Pbuy": [0.0 for _ in range(24)],
            "Psell": [0.0 for _ in range(24)],
            "SoC": [initial_states["SoC"] for _ in range(24)],
            "Pcharged": [0.0 for _ in range(24)],
            "Pdischarged": [0.0 for _ in range(24)]
        }
        return peak_power, operational_costs, final_states, hourly_data, hourly_grid_costs, daily_grid_cost,billing_demand
        
# Main function to evaluate the stochastic optimization
def evaluate_stochastic_optimization():
    yearly_results = {}
    operational_vars = {}
    path_peak_values = {}

    
    # Calculate investment cost separately (only once, not per path)
    # Investment is in first year (2025)
    investment_cost = (pv_capacity - 0.4) * PV_Capital_Cost*(15/20) + battery_capacity * Battery_Capital_Cost

    #PV lifetime is 20 years, so its capital cost is adjusted based on the planning horizon of 15 years in this study. 
    #Campus has a capacity of .4MW already installed on campus, so it is excluded from the term investment cost. 

    discounted_investment_cost = investment_cost  # First year, so no discount
    
    total_operational_npv = 0
    
    for path in paths:
        print(f"Processing Path {path} (Scenario {paths[path][2025]})")
        
        # Initialize path-specific data structures
        path_operational_cost = 0
        path_peak_values[path] = historical_peaks.copy()  # Start with historical peaks
        yearly_results[path] = {}
        operational_vars[path] = {}
       
        # Initialize state variables for this path
        initial_states = {
            "CHP_on": 1,  # Start with CHP on
            "CHP_generation": 15,
            "SoC": 0.9,  # Start with battery at 100% charge
            "Remaining_Up_Time": 0,
            "Remaining_Down_Time": 0
        }
        
        # Process each year in this path
        for year_idx, year in enumerate(years):
            print(f"  Processing Year {year} for Path {path} (Scenario {paths[path][year]})")
            scenario = paths[path][year]
            
            # Initialize yearly data structures
            yearly_operational_cost = 0
            operational_vars[path][year] = {
                "CHP_generation": {},
                "Pbuy": {},
                "Psell": {},
                "SoC": {},
                "Pcharged": {},
                "Pdischarged": {},
                "peak_powers": {},
                "pratchet_values": {},
                "grid_hourly_cost": {},  
                 "daily_grid_cost": {}    
            }
            
            # Process each day in this year
            for day in range(1, days_in_year + 1):

                relevant_peaks = path_peak_values[path][-73:] #It is 73 instead of 365 because of downsampling factor. 
                pratchet_value = 0.9 * max(relevant_peaks)
                
                operational_vars[path][year]["pratchet_values"][day] = pratchet_value
                
                # Run optimization for this day - pass path and year_idx
                peak_power, daily_cost, final_states, hourly_data, hourly_grid_costs, daily_grid_cost,billing_demand = run_daily_optimization(
                day, year, scenario, initial_states, pratchet_value, path, year_idx
                )

                operational_vars[path][year]["daily_grid_cost"][day] = daily_grid_cost
                base_hour = (day - 1) * 24 + 1
                for h in range(24):
                     hour_idx = base_hour + h
                     operational_vars[path][year]["grid_hourly_cost"][hour_idx] = hourly_grid_costs[h]

                                    # Add a new data structure for billing demand:
                operational_vars[path][year]["billing_demand"] = {}

                # Store the billing demand by day:
                operational_vars[path][year]["billing_demand"][day] = billing_demand
                
                # Print progress every 60 days
                if day % 60 == 0:
                    print(f"    Day {day}/{days_in_year} - Year {year} - Path {path} (Scenario {scenario})")
                
                # Store the peak power for this day
                path_peak_values[path].append(peak_power)
                operational_vars[path][year]["peak_powers"][day] = peak_power
                
                # Update yearly operational cost
                # daily_cost is already discounted and probability-weighted
                yearly_operational_cost += daily_cost
                
                # Store hourly operational data
                base_hour = (day - 1) * 24 + 1
                for h in range(24):
                    hour_idx = base_hour + h
                    operational_vars[path][year]["CHP_generation"][hour_idx] = hourly_data["CHP_generation"][h]
                    operational_vars[path][year]["Pbuy"][hour_idx] = hourly_data["Pbuy"][h]
                    operational_vars[path][year]["Psell"][hour_idx] = hourly_data["Psell"][h]
                    operational_vars[path][year]["SoC"][hour_idx] = hourly_data["SoC"][h]
                    operational_vars[path][year]["Pcharged"][hour_idx] = hourly_data["Pcharged"][h]
                    operational_vars[path][year]["Pdischarged"][hour_idx] = hourly_data["Pdischarged"][h]
                
                # Update initial states for next day
                initial_states = final_states.copy()
            
            # No need to apply discount factor here as it's already applied in the daily optimization
            path_operational_cost += yearly_operational_cost
            
            # Store yearly results for reporting
            if year == 2024:
                yearly_results[path][year] = {
                    "investment_cost": discounted_investment_cost,
                    "operational_cost": yearly_operational_cost,
                    "total_cost": discounted_investment_cost + yearly_operational_cost
                }
            else:
                yearly_results[path][year] = {
                    "investment_cost": 0,  # No investment in later years
                    "operational_cost": yearly_operational_cost,
                    "total_cost": yearly_operational_cost
                }
            
            print(f"  Year {year} completed for Path {path} - Yearly Cost: ${yearly_operational_cost:,.2f}")
        
        # No need to weight by probability as it's already included in daily costs
        total_operational_npv += path_operational_cost
        
        print(f"Completed Path {path} - Total NPV: ${path_operational_cost:,.2f}")
    
    # Final NPV is deterministic investment cost plus expected operational costs
    total_npv = total_operational_npv + discounted_investment_cost
    
    # Print final results
    print("\nStochastic Optimization Complete")
    print(f"PV Capacity: {pv_capacity} MW, Battery Capacity: {battery_capacity} MW")
    print(f"Investment Cost: ${discounted_investment_cost:,.2f}")
    print(f"Total Operational NPV: ${total_operational_npv:,.2f}")
    print(f"Total NPV: ${total_npv:,.2f}")
    
    # Return values for further processing
    return total_npv, yearly_results, operational_vars, path_peak_values, {
        "pv_capacity": pv_capacity,
        "battery_capacity": battery_capacity,
        "investment_cost": discounted_investment_cost,
        "total_operational_npv": total_operational_npv,
        "total_npv": total_npv
    }

def save_results_to_excel(yearly_results, operational_vars, path_peak_values, final_summary):
    
    results_dir = r"C:\University\Best Estimate\Conference\Results\Final\Results_1.0_0.8"
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
    
    print(f"Starting to save results to {results_dir}")
    print(f"Number of paths in operational_vars: {len(operational_vars)}")
    print(f"Paths in operational_vars: {list(operational_vars.keys())}")
    
    try:
        # Combine yearly results
        yearly_data = []
        for path, path_data in yearly_results.items():
            for year, year_data in path_data.items():
                yearly_data.append({
                    'Path': path,
                    'Year': year,
                    'Scenario': paths[path][year],
                    'Investment_Cost': year_data["investment_cost"],
                    'Operational_Cost': year_data["operational_cost"],
                    'Total_Cost': year_data["total_cost"]
                })
        
        yearly_df = pd.DataFrame(yearly_data)
        
        # Save operational variables - simplified format
        combination_name = f"PV{pv_capacity}MW_Bat{battery_capacity}MW"
        
        # Counter for tracking progress
        total_files = 0
        saved_files = 0
        
        # Save peak values as a separate file
        peak_data = []
        for path, peaks in path_peak_values.items():
            for i, peak in enumerate(peaks):
                peak_data.append({
                    'Path': path,
                    'Index': i,
                    'Peak_Value': peak
                })
        
        peak_df = pd.DataFrame(peak_data)
        peak_file_path = os.path.join(results_dir, f'{combination_name}_peak_values.xlsx')
        print(f"Saving peak values to: {peak_file_path}")
        peak_df.to_excel(peak_file_path, index=False)
        
        # Save operational variables
        for path in operational_vars:
            print(f"Processing path {path}")
            for year in operational_vars[path]:
                print(f"  Processing year {year} for path {path}")
                # Save operational variables - just values in sequential order
                # Only save the main variables: CHP_generation, Pbuy, Psell, SoC, Pcharged, Pdischarged
                for var_name in ["CHP_generation", "Pbuy", "Psell", "SoC", "Pcharged", "Pdischarged", "grid_hourly_cost"]:
                    total_files += 1
                    var_data = operational_vars[path][year][var_name]
                    
                    # Sort by hour and extract just the values
                    sorted_hours = sorted(var_data.keys())
                    if not sorted_hours:
                        print(f"    WARNING: No data for {var_name} in path {path}, year {year}")
                        continue
                        
                    values = [var_data[hour] for hour in sorted_hours]
                    
                    # Create DataFrame with just the values
                    df_var = pd.DataFrame({
                        'Hour': sorted_hours,
                        'Value': values
                    })
                    
                    
                    file_path = os.path.join(results_dir, f"{combination_name}_Path{path}_Year{year}_{var_name}.xlsx")
                    print(f"    Saving file: {file_path}")
                    df_var.to_excel(file_path, index=False)
                    saved_files += 1
                
                # Also save pratchet values and peak powers
                if "pratchet_values" in operational_vars[path][year]:
                    pratchet_data = []
                    for day, value in operational_vars[path][year]["pratchet_values"].items():
                        pratchet_data.append({
                            'Day': day,
                            'Pratchet_Value': value
                        })
                    
                    if pratchet_data:
                        df_pratchet = pd.DataFrame(pratchet_data)
                        file_path = os.path.join(results_dir, f"{combination_name}_Path{path}_Year{year}_pratchet_values.xlsx")
                        print(f"    Saving file: {file_path}")
                        df_pratchet.to_excel(file_path, index=False)
                        saved_files += 1
                        total_files += 1
                
                if "peak_powers" in operational_vars[path][year]:
                    peak_power_data = []
                    for day, value in operational_vars[path][year]["peak_powers"].items():
                        peak_power_data.append({
                            'Day': day,
                            'Peak_Power': value
                        })
                    
                    if peak_power_data:
                        df_peak_powers = pd.DataFrame(peak_power_data)
                        file_path = os.path.join(results_dir, f"{combination_name}_Path{path}_Year{year}_peak_powers.xlsx")
                        print(f"    Saving file: {file_path}")
                        df_peak_powers.to_excel(file_path, index=False)
                        saved_files += 1
                        total_files += 1

                        if "daily_grid_cost" in operational_vars[path][year]:
                            daily_grid_data = []
                            for day, value in operational_vars[path][year]["daily_grid_cost"].items():
                                daily_grid_data.append({
                                    'Day': day,
                                    'Value': value
                                })
                            
                            if daily_grid_data:
                                df_daily_grid = pd.DataFrame(daily_grid_data)
                                file_path = os.path.join(results_dir, f"{combination_name}_Path{path}_Year{year}_daily_grid_cost.xlsx")
                                print(f"    Saving file: {file_path}")
                                df_daily_grid.to_excel(file_path, index=False)
        
        
            # Add "billing_demand" to your list of variables to save:
                if "billing_demand" in operational_vars[path][year]:
                    billing_demand_data = []
                    for day, value in operational_vars[path][year]["billing_demand"].items():
                        billing_demand_data.append({
                            'Day': day,
                            'Value': value
                        })
                    
                    if billing_demand_data:
                        df_billing_demand = pd.DataFrame(billing_demand_data)
                        file_path = os.path.join(results_dir, f"{combination_name}_Path{path}_Year{year}_billing_demand.xlsx")
                        print(f"    Saving file: {file_path}")
                        df_billing_demand.to_excel(file_path, index=False)
                        saved_files += 1
                        total_files += 1
        
        
        
        
        # Save main results to Excel
        yearly_file_path = os.path.join(results_dir, f'{combination_name}_yearly_results.xlsx')
        print(f"Saving yearly results to: {yearly_file_path}")
        yearly_df.to_excel(yearly_file_path, index=False)
        
        # Save final summary results
        summary_df = pd.DataFrame({
            'Parameter': ['PV Capacity (MW)', 'Battery Capacity (MW)', 'Investment Cost ($)', 
                          'Total Operational NPV ($)', 'Total NPV ($)'],
            'Value': [
                final_summary['pv_capacity'],
                final_summary['battery_capacity'],
                final_summary['investment_cost'],
                final_summary['total_operational_npv'],
                final_summary['total_npv']
            ]
        })
        summary_file_path = os.path.join(results_dir, f'{combination_name}_final_summary.xlsx')
        print(f"Saving final summary to: {summary_file_path}")
        summary_df.to_excel(summary_file_path, index=False)
        
        print(f"Results saved successfully to {results_dir}")
        print(f"Saved {saved_files} out of {total_files} expected files")
        
    except Exception as e:
        print(f"ERROR saving results: {e}")
        import traceback
        traceback.print_exc()

# Execute the stochastic optimization
if __name__ == "__main__":
    total_npv, yearly_results, operational_vars, path_peak_values, final_summary = evaluate_stochastic_optimization()
    
    # For debugging
    print("\nChecking operational_vars structure before saving:")
    for path in sorted(operational_vars.keys()):
        years = sorted(operational_vars[path].keys())
        print(f"Path {path}: Years {years}")
        for year in years:
            var_names = operational_vars[path][year].keys()
            print(f"  Year {year}: Variables {list(var_names)}")
            for var_name in ["CHP_generation", "Pbuy", "Psell", "SoC", "Pcharged", "Pdischarged"]:
                if var_name in operational_vars[path][year]:
                    hours = len(operational_vars[path][year][var_name])
                    print(f"    {var_name}: {hours} hours of data")
    
    # Uncomment to save results
    save_results_to_excel(yearly_results, operational_vars, path_peak_values, final_summary)