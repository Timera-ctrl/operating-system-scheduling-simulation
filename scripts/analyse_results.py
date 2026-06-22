import glob
import os

import pandas as pd
import matplotlib.pyplot as plt


RESULTS_DIR = "results"
GRAPHS_DIR = os.path.join(RESULTS_DIR, "graphs")

os.makedirs(GRAPHS_DIR, exist_ok=True)


def load_order_data():
    files = sorted(glob.glob(os.path.join(RESULTS_DIR, "*_orders.csv")))

    if not files:
        raise FileNotFoundError("No *_orders.csv files found in results/.")

    frames = []
    for file in files:
        df = pd.read_csv(file)
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    return combined


def save_combined_data(df):
    output_path = os.path.join(RESULTS_DIR, "all_orders_combined.csv")
    df.to_csv(output_path, index=False)
    print(f"Saved combined order data to {output_path}")


def make_order_summary(df):
    metrics = ["response_time", "waiting_time", "turnaround_time"]

    summary = (
        df.groupby(["scheduler", "no_patrons"])[metrics]
        .agg(["mean", "median", "std", "min", "max"])
        .reset_index()
    )

    # Flatten multi-level column names
    summary.columns = [
        "_".join(col).strip("_") if isinstance(col, tuple) else col
        for col in summary.columns
    ]

    output_path = os.path.join(RESULTS_DIR, "order_metric_summary.csv")
    summary.to_csv(output_path, index=False)
    print(f"Saved order metric summary to {output_path}")

    return summary


def make_patron_waiting_summary(df):
    patron_waits = (
        df.groupby(["run_id", "scheduler", "no_patrons", "seed", "patron_id"])["waiting_time"]
        .sum()
        .reset_index(name="total_patron_waiting_time")
    )

    summary = (
        patron_waits.groupby(["scheduler", "no_patrons"])["total_patron_waiting_time"]
        .agg(["mean", "median", "std", "min", "max"])
        .reset_index()
    )

    output_path_1 = os.path.join(RESULTS_DIR, "patron_total_waiting_times.csv")
    output_path_2 = os.path.join(RESULTS_DIR, "patron_waiting_summary.csv")

    patron_waits.to_csv(output_path_1, index=False)
    summary.to_csv(output_path_2, index=False)

    print(f"Saved patron total waiting times to {output_path_1}")
    print(f"Saved patron waiting summary to {output_path_2}")

    return patron_waits, summary


def make_throughput_summary(df):
    run_summary = (
        df.groupby(["run_id", "scheduler", "no_patrons", "seed"])
        .agg(
            completed_orders=("drink_name", "count"),
            first_arrival=("arrival_time", "min"),
            final_completion=("completion_time", "max"),
        )
        .reset_index()
    )

    run_summary["simulation_duration_ms"] = (
        run_summary["final_completion"] - run_summary["first_arrival"]
    )

    run_summary["throughput_orders_per_second"] = (
        run_summary["completed_orders"] / (run_summary["simulation_duration_ms"] / 1000.0)
    )

    throughput_summary = (
        run_summary.groupby(["scheduler", "no_patrons"])["throughput_orders_per_second"]
        .agg(["mean", "median", "std", "min", "max"])
        .reset_index()
    )

    output_path_1 = os.path.join(RESULTS_DIR, "run_throughput.csv")
    output_path_2 = os.path.join(RESULTS_DIR, "throughput_summary.csv")

    run_summary.to_csv(output_path_1, index=False)
    throughput_summary.to_csv(output_path_2, index=False)

    print(f"Saved run throughput to {output_path_1}")
    print(f"Saved throughput summary to {output_path_2}")

    return run_summary, throughput_summary


def plot_metric_lines(df, metric, title, ylabel, filename):
    plt.figure(figsize=(9, 6))

    grouped = (
        df.groupby(["scheduler", "no_patrons"])[metric]
        .mean()
        .reset_index()
    )

    for scheduler in sorted(grouped["scheduler"].unique()):
        data = grouped[grouped["scheduler"] == scheduler]
        plt.plot(data["no_patrons"], data[metric], marker="o", label=scheduler)

    plt.title(title)
    plt.xlabel("Number of patrons")
    plt.ylabel(ylabel)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    path = os.path.join(GRAPHS_DIR, filename)
    plt.savefig(path, dpi=200)
    plt.close()
    print(f"Saved graph to {path}")


def plot_metric_boxplot(df, metric, title, ylabel, filename):
    schedulers = sorted(df["scheduler"].unique())
    data = [df[df["scheduler"] == scheduler][metric] for scheduler in schedulers]

    plt.figure(figsize=(9, 6))
    plt.boxplot(data, labels=schedulers, showfliers=True)

    plt.title(title)
    plt.xlabel("Scheduler")
    plt.ylabel(ylabel)
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()

    path = os.path.join(GRAPHS_DIR, filename)
    plt.savefig(path, dpi=200)
    plt.close()
    print(f"Saved graph to {path}")


def plot_throughput(run_summary):
    plt.figure(figsize=(9, 6))

    grouped = (
        run_summary.groupby(["scheduler", "no_patrons"])["throughput_orders_per_second"]
        .mean()
        .reset_index()
    )

    for scheduler in sorted(grouped["scheduler"].unique()):
        data = grouped[grouped["scheduler"] == scheduler]
        plt.plot(
            data["no_patrons"],
            data["throughput_orders_per_second"],
            marker="o",
            label=scheduler,
        )

    plt.title("Mean throughput by scheduler")
    plt.xlabel("Number of patrons")
    plt.ylabel("Throughput (completed orders per second)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    path = os.path.join(GRAPHS_DIR, "throughput_mean_by_scheduler.png")
    plt.savefig(path, dpi=200)
    plt.close()
    print(f"Saved graph to {path}")


def main():
    df = load_order_data()

    raw_count = len(df)

    invalid_mask = (
        (df["response_time"] < 0) |
        (df["waiting_time"] < 0) |
        (df["turnaround_time"] < 0) |
        (df["completion_time"] < df["service_start_time"]) |
        (df["service_start_time"] < df["arrival_time"])
    )

    invalid_rows = df[invalid_mask]
    invalid_path = os.path.join(RESULTS_DIR, "invalid_timing_rows.csv")
    invalid_rows.to_csv(invalid_path, index=False)

    df = df[~invalid_mask].copy()
    clean_count = len(df)

    print(f"Loaded {raw_count} order rows.")
    print(f"Removed {raw_count - clean_count} invalid timing rows.")
    print(f"Saved invalid timing rows to {invalid_path}.")

    save_combined_data(df)
    make_order_summary(df)
    patron_waits, _ = make_patron_waiting_summary(df)
    run_summary, _ = make_throughput_summary(df)

    plot_metric_lines(
        df,
        "response_time",
        "Mean response time by scheduler",
        "Mean response time (ms)",
        "response_time_mean_by_scheduler.png",
    )

    plot_metric_lines(
        df,
        "waiting_time",
        "Mean waiting time by scheduler",
        "Mean waiting time (ms)",
        "waiting_time_mean_by_scheduler.png",
    )

    plot_metric_lines(
        df,
        "turnaround_time",
        "Mean turnaround time by scheduler",
        "Mean turnaround time (ms)",
        "turnaround_time_mean_by_scheduler.png",
    )

    plot_metric_boxplot(
        df,
        "waiting_time",
        "Distribution of per-order waiting time by scheduler",
        "Waiting time (ms)",
        "waiting_time_distribution_by_scheduler.png",
    )

    plot_metric_boxplot(
        patron_waits,
        "total_patron_waiting_time",
        "Distribution of total patron waiting time by scheduler",
        "Total patron waiting time (ms)",
        "patron_total_waiting_distribution_by_scheduler.png",
    )

    plot_throughput(run_summary)

    print("Analysis complete.")


if __name__ == "__main__":
    main()
