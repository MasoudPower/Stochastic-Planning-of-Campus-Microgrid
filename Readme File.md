# Campus Energy Planning Optimization

This repository contains a set of Python scripts and configuration files used for performing long-term stochastic optimization of a campus energy system. The focus is on evaluating the impact of different PV and Battery Energy Storage System (BESS) capacities under various economic and load scenarios.

## 📁 Repository Structure

### 🔧 `config_conference.json`
Contains configuration parameters used across all scripts, such as simulation horizon, economic assumptions, and PV/BESS capacity settings. This acts as the central input file for scenario-based planning studies.

---

### ⚙️ Optimization Modules

- **`Optimization for Basecase.py`**  
  Runs the baseline optimization without any additional PV or BESS installations. Useful for benchmarking system performance under existing infrastructure.

- **`Optimization with BESS and Additional PV.py`**  
  Extends the basecase by simulating configurations that include additional PV panels and BESS. Tracks operational performance and economic indicators.

- **`Wrapper Code.py`**  
  Automates the execution of multiple optimization runs across combinations of PV (0.8MW, 1.2MW, 1.6MW, 2.0MW) and BESS sizes (0.5MW, 1.0MW, 2.0MW). Facilitates batch processing and structured result collection.

---

### 🔄 Data Handling & Preprocessing

- **`Scenario Generation.py`**  
  Generates future scenarios of electricity prices, natural gas rates, and load demands using stochastic methods. Creates 8 distinct scenarios to account for uncertainty in the optimization model.

- **`Downsampling Code.py`**  
  Reduces temporal resolution of input data to every 5th day to lower the computational cost. 

---

### 🚨 Error Detection & Post-Processing

- **`Error Detection.py`**  
  Identifies days where the optimization becomes infeasible under certain PV and BESS configurations and scenarios by analyzing log files.

- **`Infeasible Days Handler.py`**  
  Applies corrective strategies to assign operation costs to infeasible days using average daily costs from similar operational periods.

- **`BESS O&M Adjustment.py`**  
  Adjusts the operation and maintenance costs of the BESS systems, accounting for capacity differences and applying proper discount rates over the 15-year planning horizon.

---

## 🧪 How to Use

1. **Configure simulation settings** in `config_conference.json`.
2. **Run scenario generation** via `Scenario Generation.py`.
3. **Downsample input data** using `Downsampling Code.py`.
4. **Execute the optimization**:
    - For basecase: `Optimization for Basecase.py`
    - For PV+BESS cases: `Optimization with BESS and Additional PV.py`
    - For batch mode: `Wrapper Code.py`
5. **Check feasibility** with `Error Detection.py`.
6. **Handle infeasible cases** using `Infeasible Days Handler.py`.
7. **Adjust BESS costs** via `BESS O&M Adjustment.py`.

---

## 💻 Requirements

- Python 3.x
- Pyomo optimization framework
- CPLEX solver (commercial license required)
- Pandas and NumPy for data handling
- Basic understanding of power systems and energy economics

---

## 📊 Results and Output

The optimization results are saved in organized directories with the following naming convention:
- `Results_{battery_capacity}_{pv_capacity}`

Each directory contains:
- Yearly cost summaries
- Hourly operational variables for each scenario and year
- Peak power and billing demand values
- Operational costs breakdowns

---


## 📬 Contact

For questions, feel free to reach out to [Masoud Hajian foroushani](mailto:masoud.hajianforoush@ucalgary.ca).