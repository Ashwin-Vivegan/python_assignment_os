"""
Part 3: CPU & Memory Usage Graph
System Resource Monitor & Process Analyzer
Records CPU and Memory usage every 1 second for 15 seconds,
then saves graphs to outputs/ folder.
"""

import psutil
import time
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import os

# ── Configuration ──────────────────────────────────────────
DURATION    = 15   # seconds to record
INTERVAL    = 1    # seconds between samples
OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "outputs")
# ───────────────────────────────────────────────────────────


def collect_data():
    """Sample CPU and Memory usage every INTERVAL seconds for DURATION seconds."""
    timestamps  = []
    cpu_values  = []
    mem_values  = []

    print("=" * 55)
    print("  SYSTEM RESOURCE MONITOR - PART 3")
    print("  Recording CPU & Memory Usage for 15 seconds...")
    print("=" * 55)
    print(f"  {'Time (s)':<12} {'CPU Usage %':<15} {'Memory Usage %'}")
    print("  " + "-" * 43)

    # Prime the CPU counter (first call always returns 0.0)
    psutil.cpu_percent(interval=None)

    for i in range(DURATION):
        t   = i + 1
        cpu = psutil.cpu_percent(interval=INTERVAL)   # blocking, waits 1 s
        mem = psutil.virtual_memory().percent

        timestamps.append(t)
        cpu_values.append(cpu)
        mem_values.append(mem)

        print(f"  {t:<12} {cpu:<15.1f} {mem:.1f}")

    print("=" * 55)
    return timestamps, cpu_values, mem_values


def save_graphs(timestamps, cpu_values, mem_values):
    """Plot and save CPU and Memory graphs."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    style_kwargs = dict(linewidth=2, marker='o', markersize=4)

    # ── CPU Graph ──────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(timestamps, cpu_values, color='royalblue', label='CPU Usage %', **style_kwargs)
    ax.fill_between(timestamps, cpu_values, alpha=0.15, color='royalblue')
    ax.set_title('CPU Usage Over Time', fontsize=14, fontweight='bold', pad=12)
    ax.set_xlabel('Time (seconds)', fontsize=11)
    ax.set_ylabel('CPU Usage (%)', fontsize=11)
    ax.set_xlim(1, DURATION)
    ax.set_ylim(0, 100)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    ax.yaxis.set_major_locator(ticker.MultipleLocator(10))
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(fontsize=10)
    plt.tight_layout()
    cpu_path = os.path.join(OUTPUT_DIR, 'cpu_graph.png')
    plt.savefig(cpu_path, dpi=150)
    plt.close()
    print(f"  [✓] CPU graph saved → {cpu_path}")

    # ── Memory Graph ───────────────────────────────────────
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(timestamps, mem_values, color='tomato', label='Memory Usage %', **style_kwargs)
    ax.fill_between(timestamps, mem_values, alpha=0.15, color='tomato')
    ax.set_title('Memory Usage Over Time', fontsize=14, fontweight='bold', pad=12)
    ax.set_xlabel('Time (seconds)', fontsize=11)
    ax.set_ylabel('Memory Usage (%)', fontsize=11)
    ax.set_xlim(1, DURATION)
    ax.set_ylim(0, 100)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    ax.yaxis.set_major_locator(ticker.MultipleLocator(10))
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(fontsize=10)
    plt.tight_layout()
    mem_path = os.path.join(OUTPUT_DIR, 'memory_graph.png')
    plt.savefig(mem_path, dpi=150)
    plt.close()
    print(f"  [✓] Memory graph saved → {mem_path}")

    print("=" * 55)
    print("  Graphs saved successfully in outputs/ folder.")
    print("=" * 55)


if __name__ == "__main__":
    timestamps, cpu_values, mem_values = collect_data()
    save_graphs(timestamps, cpu_values, mem_values)
