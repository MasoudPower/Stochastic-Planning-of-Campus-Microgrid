#Initially this code duplcaites the deterministic values for the entire planning horizon. These values are min CHP output, max CHP output, ...etc.
#Then it starts downsampling for input to optimization file (determinictic values), scenario file, and Pratchet file. 
import pandas as pd
import os

# Load original data
directory = r"C:\University\Best Estimate\Conference"
file_name = r"Input to the Optimization.xlsx"
file_name_path = os.path.join(directory, file_name)
df = pd.read_excel(file_name_path)

# Extract base columns
Index = df["Index"].tolist()
off_peak = df["Off-Peak in 2025"].tolist()
on_peak = df["On-Peak in 2025"].tolist()
Max_CHP = df["Max CHP Output in MW in 2025"].tolist()
Min_CHP = df["Min CHP Output in MW in 2025"].tolist()
PV      = df["PV Generation in MW in 2025"].tolist()

# Build column dictionary
column_data = {}

column_data["Index"] = Index

for i in range(25):
    year = i + 2024
    column_data[f"Off-Peak in {year}"] = off_peak
    column_data[f"On-Peak in {year}"] = on_peak
    column_data[f"Max CHP Output in MW in {year}"] = Max_CHP
    column_data[f"Min CHP Output in MW in {year}"] = Min_CHP
    column_data[f"PV Generation in MW in {year}"] = PV

# Create DataFrame all at once
df2 = pd.DataFrame(column_data)

# Save to Excel
df2.to_excel(r"C:\University\Best Estimate\Conference\Input to the Optimization.xlsx", index=False)


# Downsample by keeping full days (24 hours) every 5 days
rows_to_keep = []

for day in range(0, 365, 5):  # every 5th day
    start_idx = day * 24
    end_idx = start_idx + 24
    rows_to_keep.extend(range(start_idx, end_idx))

# Use .iloc to keep only those rows
df_downsampled = df2.iloc[rows_to_keep].reset_index(drop=True)

# Save downsampled data
df_downsampled.to_excel(r"C:\University\Best Estimate\Conference\Downsampled_Input to the Optimization.xlsx", index=False)


#---------------------------------------------------------------------------------------------------------------------------------------#


df = pd.read_excel(r"C:\University\Best Estimate\Conference\Scenarios.xlsx")

# Downsample by keeping full days (24 hours) every 5 days
rows_to_keep = []

for day in range(0, 365, 5):  # every 5th day
    start_idx = day * 24
    end_idx = start_idx + 24
    rows_to_keep.extend(range(start_idx, end_idx))

# Use .iloc to keep only those rows
df_downsampled = df.iloc[rows_to_keep].reset_index(drop=True)

# Save downsampled data
df_downsampled.to_excel(r"C:\University\Best Estimate\Conference\Scenarios_Downsampled.xlsx", index=False)


#---------------------------------------------------------------------------------------------------------------------------------------#


df = pd.read_excel(r"C:\University\Best Estimate\Conference\Daily_peak.xlsx")
df_downsampled = df[::5]
df_downsampled.to_excel(r"C:\University\Best Estimate\Conference\Downsampled Files\Downsampled_Daily_peak.xlsx", index=False)