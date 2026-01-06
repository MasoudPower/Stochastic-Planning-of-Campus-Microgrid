import os
import subprocess
import time
from datetime import datetime

# Define the parameter combinations to evaluate
pv_capacities = [0.8, 1.2, 1.6, 2.0]          # PV capacities in MW
battery_capacities = [0.5, 1.0, 2.0]          # Battery capacities in MW

# Base directory for storing optimization results
base_results_dir = r"C:\University\Best Estimate\Conference\Results\Final\NREL"

# Path to the original Python optimization script
script_path = r"C:\University\Best Estimate\Code\Optimization with BESS and Additional PV.py"

# Loop over all combinations of battery and PV sizes
for battery_capacity in battery_capacities:
    for pv_capacity in pv_capacities:
        print(f"\n{'='*80}")
        print(f"STARTING OPTIMIZATION FOR PV={pv_capacity}MW, BATTERY={battery_capacity}MW")
        print(f"{'='*80}\n")

        # Create a unique result directory for each combination
        results_dir = os.path.join(base_results_dir, f"Results_{battery_capacity}_{pv_capacity}")
        os.makedirs(results_dir, exist_ok=True)

        # Define path for the log file inside the results directory
        log_file_path = os.path.join(results_dir, f"log_Bat{battery_capacity}_PV{pv_capacity}.txt")

        # Define path for the temporary script that will be dynamically created
        temp_script_path = f"C:\\University\\Best Estimate\\Code\\temp_script_{battery_capacity}_{pv_capacity}.py"

        # Read the base script
        with open(script_path, 'r') as f:
            script_content = f.read()

        # Replace static parameters with dynamic values for this iteration
        script_content = script_content.replace(
            "pv_capacity = 2  # PV size in MW", 
            f"pv_capacity = {pv_capacity}  # PV size in MW"
        )

        script_content = script_content.replace(
            "battery_capacity = 2  # Battery Power in MW", 
            f"battery_capacity = {battery_capacity}  # Battery Power in MW"
        )

        # Adjust the output directory in the script
        script_content = script_content.replace(
            'results_dir = r"C:\University\Best Estimate\Conference\Results\Final\Results_1.0_0.8"',
            f'results_dir = r"{results_dir}"'
        )

        # Save the modified script to a new file
        with open(temp_script_path, 'w') as f:
            f.write(script_content)

        try:
            with open(log_file_path, 'w') as log_file:
                start_time = time.time()

                # Write a timestamp and header info to the log file
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                header = f"Starting optimization at {timestamp}\n"
                header += f"PV Capacity: {pv_capacity} MW\n"
                header += f"Battery Capacity: {battery_capacity} MW\n"
                header += f"{'-'*80}\n\n"

                log_file.write(header)
                print(header)

                # Run the temporary script using subprocess and log real-time output
                process = subprocess.Popen(
                    ['python', temp_script_path],
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.STDOUT,
                    universal_newlines=True
                )

                # Print and write each output line from the running script
                for line in process.stdout:
                    print(line, end='')       # Print to console
                    log_file.write(line)      # Save to log
                    log_file.flush()          # Flush buffer to file. It ensures that any data currently held in memory (the buffer) is immediately written to disk

                # Wait for the subprocess to complete
                process.wait()

                end_time = time.time()
                duration = end_time - start_time

                # Log completion message and timing
                completion_msg = f"\nCompleted in {duration:.2f} seconds with exit code {process.returncode}\n"
                completion_msg += f"Finished at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                completion_msg += f"{'-'*80}\n"

                print(completion_msg)
                log_file.write(completion_msg)

        except Exception as e:
            # If anything goes wrong, log the error
            error_msg = f"Error running script for PV={pv_capacity}, Battery={battery_capacity}: {str(e)}"
            print(error_msg)
            with open(log_file_path, 'a') as log_file:
                log_file.write(error_msg)

        # Clean up: remove the temporary script after the run
        os.remove(temp_script_path)

        print(f"Results and log saved to: {results_dir}")

print("\nAll optimizations completed!")
