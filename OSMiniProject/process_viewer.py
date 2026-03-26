"""
Part 2: Process List Viewer
System Resource Monitor & Process Analyzer
"""

import psutil


def get_top_processes(n=5):
    """Return top N processes sorted by CPU usage."""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            info = proc.info
            processes.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    # First pass: collect cpu_percent (non-blocking, initializes counters)
    # Wait briefly and re-sample for accurate CPU readings
    import time
    time.sleep(1)
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            info = proc.info
            if info['cpu_percent'] is None:
                info['cpu_percent'] = 0.0
            if info['memory_percent'] is None:
                info['memory_percent'] = 0.0
            processes.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    # Sort by CPU usage descending
    processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
    return processes[:n]


def display_processes():
    print("=" * 67)
    print("      SYSTEM RESOURCE MONITOR - PART 2")
    print("      Top 5 Running Processes (by CPU Usage)")
    print("=" * 67)

    # Table header
    print(f"  {'Rank':<5} {'PID':<8} {'Process Name':<25} {'CPU %':<10} {'Memory %':<10}")
    print("  " + "-" * 63)

    processes = get_top_processes(5)

    for rank, proc in enumerate(processes, start=1):
        pid     = proc['pid']
        name    = proc['name'][:24]          # truncate long names
        cpu     = proc['cpu_percent']
        mem     = proc['memory_percent']
        print(f"  {rank:<5} {pid:<8} {name:<25} {cpu:<10.2f} {mem:<10.2f}")

    print("=" * 67)
    print("  Note: CPU% may appear low during idle periods.")
    print("=" * 67)


if __name__ == "__main__":
    display_processes()
