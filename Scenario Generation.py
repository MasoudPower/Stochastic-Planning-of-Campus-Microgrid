#This code is for generating scenarios regarding electricity price, gas price and load. 

import pandas as pd
import numpy as np


#Electricity Price Scenarios

df2 = pd.read_excel(r"C:\University\Best Estimate\Pool Price Historical Data\CollectedHistoricalPoolPriceReport.xlsx" , usecols = ["Pool Price in 2023"])


Electricity_Price_S1 = pd.DataFrame()  #increase by 1 percent
Electricity_Price_S2 = pd.DataFrame()  #increase by 5 percent


for i in range(1,26):

    name = "Electricity Price in $/MWh in " + f"{2023 + i}"

    Electricity_Price_S1[name]       = df2 * (1+.01)**i
    Electricity_Price_S2[name]       = df2 * (1+.05)**i

#  Becareful! I changed the file names. S2 has the name of S1
Electricity_Price_S1.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\Electricity_Price_Scenarios\Electricity_Price_S1.xlsx", index = False)
Electricity_Price_S2.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\Electricity_Price_Scenarios\Electricity_Price_S2.xlsx", index = False)


#Gas price Scenarios

# Load the input data
df_gas_price = pd.read_excel(r"C:\University\Best Estimate\Input to Optimization.xlsx", usecols=["Gas Price in $/GJ"])
df_heat_rate = pd.read_excel(r"C:\University\Best Estimate\Input to Optimization.xlsx", usecols=["Heat Rate (GJ/MWh)"])
df_heat_rate = df_heat_rate["Heat Rate (GJ/MWh)"]

# Original projections
Gas_Price_Projection_High = {"2023":2.74, "2024":4.07, "2025":4.81, "2026":5.76, "2027":5.96, "2028":6.18, 
                            "2029":6.41, "2030":6.64, "2031":6.89, "2032":7.14, "2033":7.41}
Gas_Price_Projection_Base = {"2023":2.74, "2024":2.24, "2025":2.62, "2026":3.10, "2027":3.17, "2028":3.24, 
                            "2029":3.32, "2030":3.40, "2031":3.48, "2032":3.56, "2033":3.64}

# Function to calculate average annual increase and extend projections
def extend_projections(projections, end_year=2048):
    years = sorted([int(y) for y in projections.keys()])
    increases = []
    
    # Calculate annual increases
    for i in range(1, len(years)):
        prev_year = str(years[i-1])
        curr_year = str(years[i])
        increase = projections[curr_year] - projections[prev_year]
        increases.append(increase)
    
    # Calculate average increase
    avg_increase = sum(increases) / len(increases)
    print(avg_increase)
    
    # Extend projections
    last_year = max(years)
    last_value = projections[str(last_year)]
    
    for year in range(last_year + 1, end_year + 1):
        projections[str(year)] = round(projections[str(year - 1)] + avg_increase, 2)
    
    return projections

# Extend both projections to 2048
Gas_Price_Projection_High = extend_projections(Gas_Price_Projection_High)
Gas_Price_Projection_Base = extend_projections(Gas_Price_Projection_Base)

# Calculate differences from 2023 baseline
Gas_Price_Difference_High = {}
Gas_Price_Difference_Base = {}

for year in Gas_Price_Projection_High:
    if year == "2023":
        continue 
    Gas_Price_Difference_High[year] = round((Gas_Price_Projection_High[year] - Gas_Price_Projection_High["2023"]), 2)
    Gas_Price_Difference_Base[year] = round((Gas_Price_Projection_Base[year] - Gas_Price_Projection_Base["2023"]), 2)

# Create DataFrames for gas price scenarios
Gas_Price_S1 = pd.DataFrame()  # High
Gas_Price_S2 = pd.DataFrame()  # Base

# Generate projections for all years (2025-2048)
for year in range(2024, 2049):
    name = f"Gas Price in $/GJ in {year}"
    year_str = str(year)
    
    Gas_Price_S1[name] = df_gas_price + Gas_Price_Difference_High.get(year_str, 0)
    Gas_Price_S2[name] = df_gas_price + Gas_Price_Difference_Base.get(year_str, 0)

# Save gas price scenarios
Gas_Price_S1.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\Gas_Price_Scenarios\Gas_Price_S1.xlsx", index=False)
Gas_Price_S2.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\Gas_Price_Scenarios\Gas_Price_S2.xlsx", index=False)

# Create DataFrames for CHP cost scenarios
CHP_Cost_S1 = pd.DataFrame()  # High
CHP_Cost_S2 = pd.DataFrame()  # Base

# Calculate CHP costs for all years (2025-2048)
for year in range(2024, 2049):
    gas_price_name = f"Gas Price in $/GJ in {year}"
    chp_cost_name = f"CHP Cost in $/MWh in {year}"
    
    CHP_Cost_S1[chp_cost_name] = df_heat_rate * Gas_Price_S1[gas_price_name]
    CHP_Cost_S2[chp_cost_name] = df_heat_rate * Gas_Price_S2[gas_price_name]

# Save CHP cost scenarios
CHP_Cost_S1.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\CHP_Cost_Scenarios\CHP_Cost_S1.xlsx", index=False)
CHP_Cost_S2.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\CHP_Cost_Scenarios\CHP_Cost_S2.xlsx", index=False)


#Load scenarios


#this part of the code forecasts the future load assuming one percent load increase compared to load in 2023. Besides, temperature stays the same.  
#the reference below perdicts 26 percent load increase for between 2024 and 2043 which results in 26/19 = 1.36 percent annual load increase. 
#For this work, I am assuming 1 percent load increase of the university. 


Load_Annual_Percenatge_Increase = (1)/(100)

df  = pd.read_excel(r"C:\University\Best Estimate\Master File.xlsx")
df1 = pd.DataFrame()

Load_S1 = pd.DataFrame()
Load_S2 = pd.DataFrame()


for i in range(1,26):

    name = "Load in MWh in " + f"{2023 + i}"
    
    Load_S1[name] = df["Campus Total Load in MVA"]*(1+Load_Annual_Percenatge_Increase)**i
    Load_S2[name] = df["Campus Total Load in MVA"]

    
Load_S1.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\Load_Scenarios\Load_S1.xlsx", index = False)
Load_S2.to_excel(r"C:\University\Best Estimate\Conference\Scenario Generation\Load_Scenarios\Load_S2.xlsx", index = False)

#This code combines all scenarios. Since there are 2 scenarios for each random variable, there will be 8 scenarios in total. 


import pandas as pd
import os

# Define directories with the updated paths
chp_directory = r"C:\University\Best Estimate\Conference\Scenario Generation\CHP_Cost_Scenarios"
elec_directory = r"C:\University\Best Estimate\Conference\Scenario Generation\Electricity_Price_Scenarios"
load_directory = r"C:\University\Best Estimate\Conference\Scenario Generation\Load_Scenarios"
output_directory = r"C:\University\Best Estimate\Conference\Scenario Generation\Scenarios"
os.makedirs(output_directory, exist_ok=True)

# Define file lists
chp_files = ['CHP_Cost_S1.xlsx', 'CHP_Cost_S2.xlsx'] #High #Base
elec_files = ['Electricity_Price_S1.xlsx', 'Electricity_Price_S2.xlsx'] #1 percent, 5 percent 
load_files = ['Load_S1.xlsx', 'Load_S2.xlsx'] # 1 percent increase, constant

# Counter for renaming files from S1 to S18
scenario_counter = 1

# Loop over every combination: 3 * 3 * 2 = 18 combinations
for chp_file in chp_files:
    for elec_file in elec_files:
        for load_file in load_files:
            # Build full file paths for each file
            chp_path = os.path.join(chp_directory, chp_file)
            elec_path = os.path.join(elec_directory, elec_file)
            load_path = os.path.join(load_directory, load_file)
            
            # Read the Excel files into DataFrames
            df_chp = pd.read_excel(chp_path)
            df_elec = pd.read_excel(elec_path)
            df_load = pd.read_excel(load_path)
            
            # Combine the DataFrames horizontally (axis=1)
            combined_df = pd.concat([df_chp, df_elec, df_load], axis=1)
            
            # Insert an "Index" column at the beginning with values from 1 to 8760
            combined_df.insert(0, "Index", range(1, 8760 + 1))
            
            # Prepend the scenario prefix (e.g., "S1_") to all column names except "Index"
            prefix = f"S{scenario_counter}"
            cols = combined_df.columns.tolist()
            new_cols = [cols[0]] + [f"{prefix}_{col}" for col in cols[1:]]
            combined_df.columns = new_cols
            
            # Create an output file name using the scenario counter
            output_filename = f"S{scenario_counter}.xlsx"
            output_path = os.path.join(output_directory, output_filename)
            
            # Save the combined DataFrame to an Excel file
            combined_df.to_excel(output_path, index=False)
            print(f"Saved {output_filename}")
            
            # Increment the counter for the next scenario
            scenario_counter += 1

# Define input and output directories
input_directory = r"C:\University\Best Estimate\Conference\Scenario Generation\Scenarios"
output_directory = r"C:\University\Best Estimate\Conference\Scenario Generation\Scenarios"
os.makedirs(output_directory, exist_ok=True)

# Get list of Excel files in the input directory
files = [f for f in os.listdir(input_directory) if f.endswith('.xlsx') and f !="Scenarios.xlsx"]
files = sorted(files)  # Optional: sort files alphabetically

# List to store DataFrames
dfs = []

# Loop over files, reading each one and dropping duplicate "Index" column if needed
for idx, file in enumerate(files):
    file_path = os.path.join(input_directory, file)
    df = pd.read_excel(file_path)
    # For all files except the first one, drop the "Index" column
    if idx > 0 and 'Index' in df.columns:
        df = df.drop(columns=['Index'])
    dfs.append(df)

# Concatenate all DataFrames horizontally (axis=1)
combined_df = pd.concat(dfs, axis=1)

# Save the final combined DataFrame to a new Excel file
output_file = os.path.join(output_directory, "Scenarios.xlsx")
combined_df.to_excel(output_file, index=False)
print(f"Combined file saved as {output_file}")