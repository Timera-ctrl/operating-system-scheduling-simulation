# Operating-System Scheduling Policy Simulation

A Java-based simulation and data-analysis project comparing four CPU scheduling policies:

- First-Come First-Served
- Shortest Job First
- Priority Scheduling
- Multilevel Feedback Queue

The simulation models a bartender as the CPU, patrons as processes, drink orders as CPU bursts, and drinking time as I/O waiting.

## Project Overview

This project evaluates how different scheduling policies perform as the simulated workload increases.

The schedulers are compared using:

- response time
- waiting time
- turnaround time
- throughput
- fairness
- predictability
- starvation risk
- total waiting time per patron

The project uses controlled random seeds and multiple workload sizes to support reproducible comparisons.

## My Contribution

This project was based on a provided Java scheduling-simulation framework.

I extended the simulation to record detailed timing and scheduling data for completed orders, automated repeated experiments across scheduler configurations and workload sizes, and developed a Python analysis pipeline to aggregate results, calculate performance metrics, and generate comparative visualisations.

## Scheduling Policies

### First-Come First-Served

Processes are handled in arrival order. This policy is simple and predictable but can suffer from the convoy effect.

### Shortest Job First

Shorter jobs are prioritised. This can reduce average waiting and turnaround times but may delay longer jobs.

### Priority Scheduling

Processes are selected according to priority. This can favour urgent jobs but may introduce starvation.

### Multilevel Feedback Queue

Processes move between priority queues based on their behaviour and execution history. This aims to balance responsiveness and fairness.

## Repository Structure

```text
operating-system-scheduling-simulation/
├── src/
│   └── barScheduling/
│       ├── Barman.java
│       ├── DrinkOrder.java
│       ├── Patron.java
│       └── SchedulingSimulation.java
├── scripts/
│   ├── analyse_results.py
│   ├── run_experiments.sh
│   └── run_experiments_direct_java.sh
├── results/
│   ├── graphs/
│   ├── order_metric_summary.csv
│   ├── patron_waiting_summary.csv
│   └── throughput_summary.csv
├── README.md
├── requirements.txt
└── .gitignore
```

## Requirements

* Java Development Kit 17 or later
* Python 3
* Bash or a Linux-compatible terminal

The Python analysis dependencies are listed in `requirements.txt`.

## Compiling the Simulation

From the repository root, create the build directory and compile the Java source files:

```bash
mkdir -p bin
javac -d bin src/barScheduling/*.java
```

The compiled `.class` files will be placed inside the `bin/` directory.

## Running a Simulation

Run the simulation using:

```bash
java -cp bin barScheduling.SchedulingSimulation <number_of_patrons> <scheduler> <switch_time> <seed>
```

Example:

```bash
java -cp bin barScheduling.SchedulingSimulation 20 0 5 10
```

The arguments represent:

```text
20 = number of patrons
0  = selected scheduling policy
5  = switch time in milliseconds
10 = random seed
```

Scheduler values:

```text
0 = First-Come First-Served
1 = Shortest Job First
2 = Priority Scheduling
3 = Multilevel Feedback Queue
```

## Running the Experiments

Make the experiment scripts executable:

```bash
chmod +x scripts/run_experiments.sh
chmod +x scripts/run_experiments_direct_java.sh
```

Run the relevant script from the repository root:

```bash
./scripts/run_experiments_direct_java.sh
```

The scripts execute the simulation across multiple scheduling policies, workload sizes, and random seeds.

## Analysing the Results

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the analysis dependencies:

```bash
pip install -r requirements.txt
```

Run the analysis script:

```bash
python3 scripts/analyse_results.py
```

The analysis generates summary CSV files and visualisations comparing scheduler behaviour.

## Technologies

* Java
* Python
* Bash
* pandas
* Matplotlib
* Linux
* CPU scheduling
* Experimental data analysis

## Key Findings

The experiments demonstrate the trade-off between efficiency and fairness across scheduling policies.

Policies that prioritise shorter jobs can reduce average waiting and turnaround times, while more balanced scheduling approaches may improve fairness and reduce starvation risk under heavier workloads.
