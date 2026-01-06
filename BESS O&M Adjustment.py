import json

# Define the path to the configuration file
Path = r"C:\University\Best Estimate\Code\config_conference.json"

# Load the configuration file in JSON format
with open(Path, 'r') as f:
    config = json.load(f)

# Extract financial parameters from the configuration
financial_parameters = config["financial_parameters"]
print(financial_parameters)
USD_CAD_Rate = financial_parameters["USD_CAD_Rate"]  # USD to CAD exchange rate
print(USD_CAD_Rate)

# Extract PV and battery-related costs
pv_battery_costs = config["pv_battery_costs"]
print(pv_battery_costs)
OM_Cost_per_MW_Battery = pv_battery_costs["OM_Cost_per_MW_Battery"] * USD_CAD_Rate  # Convert O&M cost to CAD
print(OM_Cost_per_MW_Battery)

# Extract and compute discount rate considering inflation and real interest
real_discount_rate = financial_parameters["interest_rate"]
print(real_discount_rate)
inflation_rate = financial_parameters["inflation_rate"]
print(inflation_rate)
discount_rate = (1 + inflation_rate) * (1 + real_discount_rate) - 1  # Nominal discount rate
print(discount_rate)

# Define the analysis period (15 years from 2024 to 2038)
years = [i for i in range(2024, 2039)]
total_cost = 0

# Calculate the present value of annual O&M costs over the 15-year horizon
for i in range(len(years)):
    print(i)
    year = f"{i+2024}"
    print(year)
    total_cost += OM_Cost_per_MW_Battery / (1 + discount_rate)**i

# Print the total O&M costs for various battery sizes
print(f"Total O&M for BESS of 0.5   MW is {total_cost / 2}")
print(f"Total O&M for BESS of 1.0   MW is {total_cost}")
print(f"Total O&M for BESS of 2.0   MW is {total_cost * 2}")


# Print the total O&M costs for various battery sizes
print(f"Total O&M for BESS of 0.5   MW is -{total_cost / 2}")
print(f"Total O&M for BESS of 1.0   MW is {total_cost-total_cost}")
print(f"Total O&M for BESS of 2.0   MW is +{total_cost}")