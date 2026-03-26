"""
Part 1: Basic System Information
System Resource Monitor & Process Analyzer
"""

import platform
import psutil
import datetime


def display_system_info():
    print("=" * 55)
    print("      SYSTEM RESOURCE MONITOR - PART 1")
    print("      Basic System Information")
    print("=" * 55)

    # Operating System
    os_name = platform.system() + " " + platform.release()
    print(f"  Operating System  : {os_name}")
    print(f"  OS Version        : {platform.version()[:50]}")

    # CPU Cores
    physical_cores = psutil.cpu_count(logical=False)
    logical_cores  = psutil.cpu_count(logical=True)
    print(f"  CPU Physical Cores: {physical_cores}")
    print(f"  CPU Logical Cores  : {logical_cores}")

    # RAM
    mem = psutil.virtual_memory()
    total_ram     = mem.total     / (1024 ** 3)   # bytes → GB
    available_ram = mem.available / (1024 ** 3)
    used_ram      = mem.used      / (1024 ** 3)
    print(f"  Total RAM          : {total_ram:.2f} GB")
    print(f"  Used RAM           : {used_ram:.2f} GB")
    print(f"  Available RAM      : {available_ram:.2f} GB")
    print(f"  RAM Usage          : {mem.percent:.1f}%")

    # Current System Time
    now = datetime.datetime.now()
    print(f"  Current Date/Time  : {now.strftime('%Y-%m-%d %H:%M:%S')}")

    print("=" * 55)


if __name__ == "__main__":
    display_system_info()
