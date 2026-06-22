#!/bin/bash

set -e

mkdir -p bin
javac -d bin src/barScheduling/*.java

mkdir -p results

# Remove old order-level result files so this experiment set is clean
rm -f results/*_orders.csv

PATRON_COUNTS=(10 20 30 40 50)
SCHEDULERS=(0 1 2 3)
SEEDS=(10 20 30 40 50)
SWITCH_TIME=5

for patrons in "${PATRON_COUNTS[@]}"; do
  for seed in "${SEEDS[@]}"; do
    for sched in "${SCHEDULERS[@]}"; do
      echo "Running: patrons=$patrons scheduler=$sched switch=$SWITCH_TIME seed=$seed"
      java -cp bin barScheduling.SchedulingSimulation "$patrons" "$sched" "$SWITCH_TIME" "$seed" > /dev/null
    done
  done
done

echo "All experiments complete."
echo "Generated files:"
ls results/*_orders.csv
