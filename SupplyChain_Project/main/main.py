import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
import numpy as np
from analysis import *

# ---------------- ROOT ----------------
root = tk.Tk()
root.title("Smart Logistics Dashboard")
root.geometry("1050x650")
root.configure(bg="#0b1220")

df = None

# ---------------- STATE ----------------
baseline_created = False
before_value = None
bottleneck_saved = None
before_impact = None

# ---------------- LAYOUT ----------------
left_frame = tk.Frame(root, bg="#111827", width=320)
left_frame.pack(side="left", fill="y")

right_frame = tk.Frame(root, bg="#0b1220")
right_frame.pack(side="right", expand=True, fill="both")

# ---------------- TITLE ----------------
tk.Label(
    left_frame,
    text="SUPPLY CHAIN\nDASHBOARD",
    bg="#111827",
    fg="white",
    font=("Segoe UI", 16, "bold")
).pack(pady=20)

# ---------------- BUTTON STYLE ----------------
def btn(text, cmd):
    return tk.Button(
        left_frame,
        text=text,
        command=cmd,
        bg="#2563eb",
        fg="white",
        activebackground="#1d4ed8",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        padx=10,
        pady=6
    )

# ---------------- DATASET ----------------
selected_file = tk.StringVar(value="data_cold.csv")

tk.Label(left_frame, text="Dataset", bg="#111827", fg="white").pack()

tk.OptionMenu(
    left_frame,
    selected_file,
    "data_cold.csv",
    "data_urget.csv",
    "data_normal.csv"
).pack(pady=5)

def load():
    global df, baseline_created, before_value, bottleneck_saved, before_impact

    df = load_data(selected_file.get())

    baseline_created = False
    before_value = None
    bottleneck_saved = None
    before_impact = None

    messagebox.showinfo("Success", "Dataset Loaded Successfully!")

btn("Load Data", load).pack(fill="x", pady=5, padx=10)

# ---------------- WORKERS ----------------
tk.Label(left_frame, text="Workers", bg="#111827", fg="white").pack()

entry = tk.Entry(left_frame)
entry.insert(0, "2")
entry.pack(pady=5)

# ---------------- KPI CARDS ----------------
card_frame = tk.Frame(right_frame, bg="#0b1220")
card_frame.pack(pady=20)

def create_card(title, color):
    frame = tk.Frame(card_frame, bg=color, width=180, height=90)
    frame.pack_propagate(False)
    frame.pack(side="left", padx=10)

    tk.Label(frame, text=title, bg=color, fg="white",
             font=("Segoe UI", 10, "bold")).pack(pady=5)

    val = tk.Label(frame, text="--", bg=color, fg="white",
                   font=("Segoe UI", 14, "bold"))
    val.pack()
    return val

bottleneck_card = create_card("Bottleneck", "#1f2937")
before_card = create_card("Before", "#dc2626")
after_card = create_card("After", "#16a34a")
impact_card = create_card("Impact", "#7c3aed")
improve_card = create_card("Improvement", "#2563eb")

# ---------------- OUTPUT ----------------
result_box = tk.Label(
    right_frame,
    text="",
    bg="#111827",
    fg="#22c55e",
    font=("Segoe UI", 11),
    justify="left",
    padx=10,
    pady=10
)
result_box.pack(pady=10, fill="x")

suggestion_box = tk.Label(
    right_frame,
    text="",
    bg="#111827",
    fg="#38bdf8",
    font=("Segoe UI", 10),
    justify="left",
    padx=10,
    pady=10
)
suggestion_box.pack(pady=10, fill="x")

# ---------------- SIMULATION ----------------
def simulate():
    global df, baseline_created, before_value, bottleneck_saved, before_impact

    if df is None:
        messagebox.showerror("Error", "Load dataset first!")
        return

    station_delay = get_station_delay(df)
    bottleneck = get_bottleneck(station_delay)
    workers = int(entry.get())

    bottleneck_card.config(text=bottleneck)

    # ---------------- FIRST RUN ----------------
    if not baseline_created:

        before_value = station_delay[bottleneck]
        bottleneck_saved = bottleneck
        baseline_created = True

        before_impact = before_value * 3

        impact_text = "LOW"
        if before_impact > 40:
            impact_text = "CRITICAL"
        elif before_impact > 20:
            impact_text = "MODERATE"

        before_card.config(text=f"{before_value:.1f} min")
        after_card.config(text="--")
        improve_card.config(text="--")
        impact_card.config(text=impact_text)

        result_box.config(text=f"""
BEFORE OPTIMIZATION
Station: {bottleneck}

Delay: {before_value:.2f} min
Impact: {impact_text}
""")

        # SMART SUGGESTIONS
        suggestion_box.config(text=f"""
PROBLEM: Delay at {bottleneck}

CAUSE:
• Uneven workload distribution
• Manual processing delays
• High item congestion

SOLUTION:
• Increase workers at {bottleneck}
• Prioritize Cold items first
• Introduce automated handling system
""")

        return

    # ---------------- SECOND RUN ----------------
    after_value = before_value / workers
    improvement = ((before_value - after_value) / before_value) * 100

    after_impact = after_value * 3

    impact_text = "LOW"
    if after_impact > 40:
        impact_text = "CRITICAL"
    elif after_impact > 20:
        impact_text = "MODERATE"

    before_card.config(text=f"{before_value:.1f} min")
    after_card.config(text=f"{after_value:.1f} min")
    improve_card.config(text=f"{improvement:.1f}%")
    impact_card.config(text=impact_text)

    result_box.config(text=f"""
AFTER OPTIMIZATION
Station: {bottleneck_saved}

Before: {before_value:.2f} min
After: {after_value:.2f} min

Improvement: {improvement:.1f}%
Impact: {impact_text}
""")

btn("Run Optimization", simulate).pack(fill="x", pady=10, padx=10)

# ---------------- STATION GRAPH ----------------
def station_graph():
    if df is None:
        return
    station_delay = get_station_delay(df)
    plt.figure()
    station_delay.plot(kind="bar")
    plt.title("Station Delay Analysis")
    plt.show()

btn("Station Graph", station_graph).pack(fill="x", pady=5, padx=10)

# ---------------- TYPE GRAPH ----------------
def type_graph():
    if df is None:
        return
    type_delay = get_type_delay(df)
    plt.figure()
    type_delay.plot(kind="bar")
    plt.title("Type Delay Analysis")
    plt.show()

btn("Type Graph", type_graph).pack(fill="x", pady=5, padx=10)

# ---------------- COMPARISON GRAPH + CONCLUSION ----------------
def comparison_graph():
    if df is None or before_value is None:
        return

    station_delay = get_station_delay(df)
    bottleneck = get_bottleneck(station_delay)
    workers = int(entry.get())

    before = station_delay.copy()
    after = station_delay.copy()

    after[bottleneck] = after[bottleneck] / workers

    x = np.arange(len(before.index))

    plt.figure()
    plt.bar(x - 0.2, before.values, 0.4, label="Before")
    plt.bar(x + 0.2, after.values, 0.4, label="After")
    plt.xticks(x, before.index)
    plt.legend()
    plt.title("Before vs After Comparison")
    plt.show()

    total_before = sum(before.values)
    total_after = sum(after.values)

    improvement = ((total_before - total_after) / total_before) * 100

    if improvement > 50:
        verdict = "EXCELLENT OPTIMIZATION"
    elif improvement > 20:
        verdict = "GOOD OPTIMIZATION"
    else:
        verdict = "LOW IMPROVEMENT"

    messagebox.showinfo(
        "Comparison Conclusion",
        f"""
{verdict}

Before: {total_before:.2f} min
After: {total_after:.2f} min

Improvement: {improvement:.1f}%

FINAL INSIGHT:
This shows system efficiency improvement after workforce optimization.
Focus should be on bottleneck reduction, not just adding workers.
"""
    )

btn("Comparison Graph", comparison_graph).pack(fill="x", pady=5, padx=10)

# ---------------- RUN ----------------
root.mainloop()
