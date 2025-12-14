# Bank Cashier Queue Simulation
# Student: M. Kosika (321428715)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Simulation Parameters
np.random.seed(42)
num_customers = 50
num_cashiers = 3

# Generate Arrival Times
inter_arrival_times = np.random.uniform(0.2, 0.8, num_customers)  
arrival_times = np.cumsum(inter_arrival_times).round(2)

# Generate Service Times
service_times = np.random.exponential(scale=4, size=num_customers).round(2)

# Queue Simulation
start_service_times = []
end_service_times = []
waiting_times = []
cashier_available_times = [0] * num_cashiers
cashier_assignments = []

for i in range(num_customers):
    earliest_cashier = np.argmin(cashier_available_times)
    start_time = max(arrival_times[i], cashier_available_times[earliest_cashier])
    end_time = start_time + service_times[i]
    waiting_time = start_time - arrival_times[i]

    start_service_times.append(round(start_time, 2))
    end_service_times.append(round(end_time, 2))
    waiting_times.append(round(waiting_time, 2))

    cashier_available_times[earliest_cashier] = end_time
    cashier_assignments.append(earliest_cashier + 1)

# Create DataFrame
df = pd.DataFrame({
    "Customer_ID": range(1, num_customers + 1),
    "Arrival_Time": arrival_times,
    "Service_Time": service_times,
    "Start_Service_Time": start_service_times,
    "End_Service_Time": end_service_times,
    "Waiting_Time": waiting_times,
    "Cashier": cashier_assignments
})

# Save CSV
df.to_csv("Bank_Cashier_Queue_Simulation_RandomGaps.csv", index=False)
print("CSV file saved successfully!")

# Metrics
average_waiting_time = df["Waiting_Time"].mean()
total_busy_time = df["Service_Time"].sum()
total_time = df["End_Service_Time"].max()
cashier_utilization = (total_busy_time / (num_cashiers * total_time)) * 100

print(f"Average waiting time: {average_waiting_time:.2f} minutes")
print(f"Cashier utilization: {cashier_utilization:.2f} %")

# Seaborn Style
sns.set(style="whitegrid", palette="pastel")

# 1) Line Chart - Waiting Time per Customer
plt.figure(figsize=(12,6))
plt.plot(df["Customer_ID"], df["Waiting_Time"], marker='o', color='royalblue', linewidth=2)
plt.axhline(average_waiting_time, color='red', linestyle='--', label=f"Average = {average_waiting_time:.2f}")
plt.title("Waiting Time per Customer", fontsize=16)
plt.xlabel("Customer ID", fontsize=12)
plt.ylabel("Waiting Time (minutes)", fontsize=12)
plt.legend()
plt.grid(True)
plt.savefig("Waiting_Time_per_Customer_LineChart.png")
plt.close()

# 2) Histogram - Waiting Time Distribution
plt.figure(figsize=(10,6))
sns.histplot(df["Waiting_Time"], bins=10, kde=True, color='skyblue')
plt.title("Distribution of Waiting Times", fontsize=16)
plt.xlabel("Waiting Time (minutes)", fontsize=12)
plt.ylabel("Number of Customers", fontsize=12)
plt.savefig("Waiting_Time_Distribution_Histogram.png")
plt.close()

# 3) Pie Chart - Cashier Utilization
busy = cashier_utilization
idle = 100 - cashier_utilization
plt.figure(figsize=(6,6))
plt.pie([busy, idle], labels=["Busy", "Idle"], autopct='%1.1f%%', explode=[0.05,0],
        colors=['orange','lightgray'], startangle=140, shadow=True)
plt.title("Cashier Utilization", fontsize=16)
plt.savefig("Cashier_Utilization_PieChart.png")
plt.close()

# 4) Bar Chart - Average Waiting Time vs Number of Cashiers
avg_waiting_times = []
for c in [2,3,4]:
    cashier_available_times_temp = [0]*c
    waiting_times_temp = []
    for i in range(num_customers):
        earliest_cashier = np.argmin(cashier_available_times_temp)
        start_time = max(arrival_times[i], cashier_available_times_temp[earliest_cashier])
        end_time = start_time + service_times[i]
        waiting_time = start_time - arrival_times[i]
        waiting_times_temp.append(waiting_time)
        cashier_available_times_temp[earliest_cashier] = end_time
    avg_waiting_times.append(np.mean(waiting_times_temp))

plt.figure(figsize=(8,5))
colors = sns.color_palette("Set2", 3)
bars = plt.bar([2,3,4], avg_waiting_times, color=colors)
plt.title("Average Waiting Time vs Number of Cashiers", fontsize=16)
plt.xlabel("Number of Cashiers", fontsize=12)
plt.ylabel("Average Waiting Time (minutes)", fontsize=12)
for bar, value in zip(bars, avg_waiting_times):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height()+0.05, f"{value:.2f}", ha='center', fontsize=10)
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.savefig("Average_Waiting_Time_vs_Cashiers_BarChart.png")
plt.close()

# 5) Gantt Chart - Cashier Busy Times
plt.figure(figsize=(12,6))
colors = sns.color_palette("tab10", num_cashiers)
for i in range(num_cashiers):
    cashier_df = df[df["Cashier"] == i+1]
    plt.barh(y=[f"Cashier {i+1}"]*len(cashier_df),
             left=cashier_df["Start_Service_Time"],
             width=cashier_df["Service_Time"],
             color=colors[i % len(colors)],
             edgecolor='black')
    for idx, row in cashier_df.iterrows():
        plt.text(row["Start_Service_Time"] + row["Service_Time"]/2, i, str(int(row["Customer_ID"])),
                 ha='center', va='center', color='black', fontsize=9)

plt.xlabel("Time (minutes)", fontsize=12)
plt.ylabel("Cashiers", fontsize=12)
plt.title("Gantt Chart - Cashier Busy Times", fontsize=16)
plt.grid(axis='x', linestyle='--', alpha=0.7)
plt.savefig("Cashier_Gantt_Chart_GanttChart.png")
plt.close()

# 6) Queue Length over Time
time_points = np.arange(0, int(total_time)+1, 1)
queue_lengths = []

for t in time_points:
    in_queue = df[(df["Arrival_Time"] <= t) & (df["End_Service_Time"] > t)]
    queue_length = max(len(in_queue) - num_cashiers, 0)
    queue_lengths.append(queue_length)

plt.figure(figsize=(12,6))
plt.plot(time_points, queue_lengths, color='purple', marker='o')
plt.title("Queue Length Over Time", fontsize=16)
plt.xlabel("Time (minutes)", fontsize=12)
plt.ylabel("Number of Customers Waiting", fontsize=12)
plt.grid(True)
plt.savefig("Queue_Length_over_Time.png")
plt.close()

# 7) Service Time Distribution
plt.figure(figsize=(10,6))
sns.histplot(df["Service_Time"], bins=10, kde=True, color='lightgreen')
plt.title("Distribution of Service Times", fontsize=16)
plt.xlabel("Service Time (minutes)", fontsize=12)
plt.ylabel("Number of Customers", fontsize=12)
plt.savefig("Service_Time_Distribution.png")
plt.close()

# 8) Cumulative Throughput Over Time
df_sorted = df.sort_values("End_Service_Time")
df_sorted["Cumulative_Customers"] = range(1, num_customers+1)
plt.figure(figsize=(12,6))
plt.step(df_sorted["End_Service_Time"], df_sorted["Cumulative_Customers"], where='post', color='red', linewidth=2)
plt.title("Cumulative Customers Served Over Time", fontsize=16)
plt.xlabel("Time (minutes)", fontsize=12)
plt.ylabel("Cumulative Customers Served", fontsize=12)
plt.grid(True)
plt.savefig("Cumulative_Throughput.png")
plt.close()

print("All charts saved successfully!")
