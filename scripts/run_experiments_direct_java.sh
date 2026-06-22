#!/bin/bash

set -e

mkdir -p bin
mkdir -p results

javac -d bin src/barScheduling/*.java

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

echo "All direct Java experiments complete."
