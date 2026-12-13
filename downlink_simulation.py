"""Simulate FIFO downlink of the existing imaging budget over 30 days.

Run after data_budget.py. Volumes are decimal MB and timestamps are UTC.
"""

from collections import deque
import math
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "results" / "downlink"
RATES = (0.5, 1, 2)
EFFICIENCY = 0.8
PREPARATION_S = 60
STATION_ID = "FMI-SOD"


def merge_windows(windows):
    merged = []
    for start, end in sorted(windows):
        if end <= start:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def usable_windows(contacts, imaging, start, end):
    """Merge contacts, spend 60 s on each union, then remove imaging time."""
    merged = merge_windows((max(a, start), min(b, end)) for a, b in contacts)
    result = []
    for a, b in merged:
        if a + pd.Timedelta(seconds=PREPARATION_S) >= b:
            continue
        pieces = [(a + pd.Timedelta(seconds=PREPARATION_S), b)]
        for x, y in imaging:
            if x >= b:
                break
            if y <= a:
                continue
            pieces = [(p, min(q, x)) for p, q in pieces if p < x] + [
                (max(p, y), q) for p, q in pieces if q > y
            ]
        result.extend((p, q) for p, q in pieces if p < q)
    return sorted(result)


def simulate(arrivals, windows, start, end, rate):
    """Return metrics and a storage trace. Latency counts completed batches."""
    events = [(start, 0, None), (end, 0, None)]
    events += [(t, 1, size) for t, size in arrivals]
    events += [(a, 2, True) for a, b in windows]
    events += [(b, 2, False) for a, b in windows]
    events.sort(key=lambda event: (event[0], event[1]))
    queue = deque()
    storage = generated = transmitted = 0.0
    latencies = []
    trace = [(start, 0.0)]
    active = False
    previous = start
    speed = rate * EFFICIENCY / 8  # decimal MB/s
    for now, kind, value in events:
        cursor = previous
        if active:
            while queue and cursor < now:
                created, remaining = queue[0]
                sent = min(remaining, (now - cursor).total_seconds() * speed)
                if sent <= 0:
                    break
                cursor += pd.Timedelta(seconds=sent / speed)
                storage -= sent
                transmitted += sent
                remaining -= sent
                if remaining < 1e-10:
                    queue.popleft()
                    latencies.append((cursor - created).total_seconds())
                else:
                    queue[0] = (created, remaining)
                trace.append((cursor, max(storage, 0.0)))
        trace.append((now, max(storage, 0.0)))
        if kind == 1:
            queue.append((now, value))
            storage += value
            generated += value
            trace.append((now, storage))
        elif kind == 2:
            active = value
        previous = now
    trace.append((end, max(storage, 0.0)))
    return {
        "generated_mb": generated, "transmitted_mb": transmitted,
        "transmitted_percent": 100 * transmitted / generated if generated else 0.0,
        "maximum_storage_mb": max(v for _, v in trace),
        "remaining_mb": max(storage, 0.0),
        "average_delivery_latency_h": sum(latencies) / len(latencies) / 3600 if latencies else float("nan"),
        "maximum_delivery_latency_h": max(latencies) / 3600 if latencies else float("nan"),
        "completed_batches": len(latencies),
    }, trace


def main():
    daily = pd.read_csv(ROOT / "data" / "daily_contact_time.csv")
    start = pd.to_datetime(daily["start_utc"], utc=True).min()
    end = start + pd.Timedelta(days=30)
    budget = pd.read_csv(ROOT / "results" / "imaging" / "imaging_data_budget.csv")
    contacts = pd.read_csv(ROOT / "data" / "station_contact_windows.csv", dtype={"station_id": str})
    contacts["start_utc"] = pd.to_datetime(contacts["start_utc"], utc=True)
    contacts["end_utc"] = pd.to_datetime(contacts["end_utc"], utc=True)
    imaging, arrivals = [], []
    previous_end = start
    for row in budget.itertuples(index=False):
        a = pd.to_datetime(row.start_utc, utc=True)
        b = pd.to_datetime(row.end_exclusive_utc, utc=True)
        if a < previous_end or b <= a or b > end:
            raise ValueError("Imaging windows must be ordered, non-overlapping and within the simulation")
        imaging.append((a, b))
        size = float(row.data_mb)
        if not math.isfinite(size) or size <= 0:
            raise ValueError("Imaging data volumes must be positive and finite")
        arrivals.append((b, size))
        previous_end = b
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    fig, ax = plt.subplots(figsize=(11, 5), constrained_layout=True)
    selected = contacts[contacts.station_id == STATION_ID]
    if selected.empty:
        raise ValueError("Missing Sodankylä contact windows")
    windows = usable_windows(zip(selected.start_utc, selected.end_utc), imaging, start, end)
    for rate in RATES:
        metrics, trace = simulate(arrivals, windows, start, end, rate)
        rows.append({"configuration": "Sodankylä", "rate_mbps": rate, **metrics})
        ax.plot([t for t, _ in trace], [v for _, v in trace], label=f"{rate:g} Mbps", linewidth=1)
    ax.set(title="Sodankylä", ylabel="Occupied storage (MB)", xlabel="UTC")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.savefig(OUTPUT / "storage_over_time.png", dpi=160)
    plt.close(fig)
    summary = pd.DataFrame(rows)
    summary.to_csv(OUTPUT / "summary.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    ax.plot(summary.rate_mbps, summary.maximum_storage_mb, marker="o", label="Sodankylä")
    ax.set(xlabel="Downlink rate (Mbps)", ylabel="Maximum occupied storage (MB)", xticks=RATES)
    ax.grid(alpha=0.3)
    ax.legend()
    fig.savefig(OUTPUT / "maximum_storage_vs_rate.png", dpi=160)
    plt.close(fig)
    output = summary.to_string(index=False)
    print(output.encode(sys.stdout.encoding or "utf-8", errors="backslashreplace").decode(sys.stdout.encoding or "utf-8"))
    print(f"Results: {OUTPUT}")


if __name__ == "__main__":
    main()
