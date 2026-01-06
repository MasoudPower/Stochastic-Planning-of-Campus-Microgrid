import os
import pandas as pd
import glob
import time

def process_configuration(base_dir, yearly_dir, bat_capacity, pv_capacity):
    """Process a specific battery and PV capacity configuration"""
    print(f"\n{'=' * 60}")
    print(f"PROCESSING: Battery {bat_capacity}MW, PV {pv_capacity}MW")
    print(f"{'=' * 60}")
    
    start_time = time.time()
    
    # Determine the folder name based on the capacities
    folder_name = f"Results_{bat_capacity}_{pv_capacity}"
    folder_path = os.path.join(base_dir, folder_name)
    print(f"Looking in folder: {folder_path}")
    
    # Load yearly operational costs
    yearly_costs = load_yearly_costs(yearly_dir, bat_capacity, pv_capacity)
        
    # Calculate daily average costs
    daily_costs = {}
    print("\nDaily average costs by path and year:")
    for (path, year), yearly_cost in yearly_costs.items():
        daily_avg = (yearly_cost / 73.0)  # Convert yearly cost to daily average. it is downsampled so we hvae only 73 days in a year. 
        daily_costs[(path, year)] = daily_avg
        print(f"Path {path}, Year {year}: ${daily_avg:.2f}/day (yearly ${yearly_cost:.2f} ÷ 73 days)")
    
    # Track zero counts and values
    zero_counts = {}
    zero_values = {}
    total_zeros = 0
    total_value = 0
    
    # Process all paths and years
    for path in range(1, 9):  # Paths 1-8
        for year in range(2024, 2039):  # Years 2024-2038
            # Construct file pattern
            file_pattern = os.path.join(folder_path, f"PV{pv_capacity}MW_Bat{bat_capacity}MW_Path{path}_Year{year}_daily_grid_cost*.xlsx")
            grid_files = glob.glob(file_pattern)
            grid_file = grid_files[0]
            
            
         
            file_name = os.path.basename(grid_file)
            print(f"\nProcessing grid file: {file_name} (Path {path}, Year {year})")
                
                # Read the file
            df = pd.read_excel(grid_file)
                
                # Find the value column
            value_column = "Value"
            print(f"  Identified value column: {value_column}")

                
            # Convert to numeric and count zeros
            zero_count = (df[value_column] == 0).sum()

            print(f"  Total rows: {len(df)}, Zero values: {zero_count}")
                
            if zero_count == 0:
                continue
                
            # Get daily average cost and calculate value
            key = (path, year)
                
            daily_avg = daily_costs[key]
            value = zero_count * daily_avg
                
                # Update tracking
            if key not in zero_counts:
                zero_counts[key] = 0
                zero_values[key] = 0
                
            zero_counts[key] = zero_count
            zero_values[key] = value
            total_zeros += zero_count
            total_value += value
                
            print(f"  Path {path}, Year {year}: {zero_count} zeros × ${daily_avg:.2f} = ${value:.2f}")
    
    # Print breakdown by path and year
    if total_zeros > 0:
        print("\nZero replacement breakdown:")
        
        path_totals = {i: 0 for i in range(1, 9)}
        
        for (path, year), count in sorted(zero_counts.items()):
            value = zero_values[(path, year)]
            print(f"Path {path}, Year {year}: {count} zeros × ${daily_costs[(path, year)]:.2f} = ${value:.2f}")
            path_totals[path] += value
        
        print("\nTotals by path:")
        for path, value in path_totals.items():
            if value > 0:
                print(f"Path {path} Total: ${value:.2f}")
        
        # Apply the downsampling factor of 5 to the total value
        final_value = total_value * 5
        print(f"\nTotal zeros found: {total_zeros}")
        print(f"Total replacement value (without downsampling): ${total_value:.2f}")
        print(f"Final replacement value (with 5× downsampling): ${final_value:.2f}")
    else:
        print("\nNo zeros found for any path/year combination.")
    
    # Calculate execution time
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Processing time: {elapsed_time:.2f} seconds")
    
    # Apply downsampling factor of 5 to the final value
    final_value = total_value * 5
    
    return {
        'bat_capacity': bat_capacity,
        'pv_capacity': pv_capacity,
        'total_zeros': total_zeros,
        'total_value': final_value,  # Include the downsampling factor
        'raw_value': total_value,    # Keep the raw value for reference
        'zero_details': {key: {'count': zero_counts[key], 'value': zero_values[key] * 5} for key in zero_counts}
    }

def load_yearly_costs(yearly_dir, bat_capacity, pv_capacity):
    """Load yearly operational costs for the specified battery and PV capacity."""
    print(f"Looking for yearly costs in: {yearly_dir}")
    
    # Use the known file pattern
    file_name = f"PV{pv_capacity}MW_Bat{bat_capacity}MW_yearly_results.xlsx"
    yearly_file = os.path.join(yearly_dir, file_name)
    
    if not os.path.exists(yearly_file):
        print(f"  Yearly results file not found: {file_name}")
        return {}
    
    print(f"  Found yearly results file: {file_name}")
    
    # Load and process the file
    df = pd.read_excel(yearly_file)
    print(f"  Columns in yearly file: {df.columns.tolist()}")
 
    # Extract costs by path and year
    yearly_costs = {}
    
    for _, row in df.iterrows():
        
        path = int(row['Path'])
        year = int(row['Year'])
        cost = float(row['Operational_Cost'])

        yearly_costs[(path, year)] = cost

    
    print(f"  Loaded {len(yearly_costs)} yearly operational costs")
    return yearly_costs


def main():
    # Base directories
    base_dir = r"C:\University\Best Estimate\Conference\Results\Final\NREL"
    yearly_dir = r"C:\University\Best Estimate\Conference\Results\Final\NREL\Yearly_Results"
    
    print(f"{'=' * 80}")
    print("ZERO VALUE REPORTING USING YEARLY OPERATIONAL COSTS")
    print(f"{'=' * 80}")
    print(f"Base Directory: {base_dir}")
    print(f"Yearly Results Directory: {yearly_dir}")
    
    # List all configurations to process
    configurations = [
        (0.5, 0.8), (0.5, 1.2), (0.5, 1.6), (0.5, 2.0),
        (1.0, 0.8), (1.0, 1.2), (1.0, 1.6), (1.0, 2.0),
        (2.0, 0.8), (2.0, 1.2), (2.0, 1.6), (2.0, 2.0)
    ]
    
    # Process all configurations
    results = []
    
    for bat, pv in configurations:
        result = process_configuration(base_dir, yearly_dir, bat, pv)
        results.append(result)
    
    # Print summary of all configurations
    print(f"\n{'=' * 80}")
    print("SUMMARY OF ALL CONFIGURATIONS")
    print(f"{'=' * 80}")
    
    print(f"{'Configuration':<20} {'Total Zeros':<15} {'Total Value (with 5× downsampling)':<35}")
    print(f"{'-' * 20} {'-' * 15} {'-' * 35}")
    
    for result in results:
        bat = result['bat_capacity']
        pv = result['pv_capacity']
        config = f"Bat {bat}MW, PV {pv}MW"
        
        zeros = result['total_zeros']
        value = result['total_value']  # This now includes the 5× downsampling
        
        print(f"{config:<20} {zeros:<15} ${value:<34.2f}")

if __name__ == "__main__":
    main()