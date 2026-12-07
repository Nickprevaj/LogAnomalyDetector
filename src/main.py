#main.py

#Import sample logs 
from src.parsers import load_logs
from src.rules import mult_failed_login, unusual_login_time, unusual_port
from src.detector import detect_anomalies, detect_anomaly_events
from src.ml_detector import build_features, cluster_logs, flag_anomalies
from pathlib import Path
from src import config
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np



logs = load_logs("data/sample_logs_with_locations.csv")

#print logs 
print(logs.head())
print("Total records:", len(logs))


anomalies = detect_anomalies(logs)
print(anomalies)

features = build_features(logs)
cluster_labels, distances = cluster_logs(features)
ml_flags = flag_anomalies(distances)

report = logs.loc[ml_flags].copy()
report["Cluster"] = cluster_labels[ml_flags]
report["ML Distance"] = distances[ml_flags]
report["ML Outlier"] = True

output = Path(config.OUTPUT_FILE)
output.parent.mkdir(parents=True, exist_ok=True)
report.to_csv(output, index = False)
print(f"Saved report to {output}")

counts = report[config.USERNAME_COL].value_counts().sort_values()

ax = counts.plot(kind="barh", figsize=(8,5))
ax.set_xlabel("Flagged login count")
ax.set_ylabel("Username")
ax.set_title("ML-Flagged Logins by User")

plt.tight_layout()
plt.savefig(output.with_name("anomaly_counts.png"))

fig, ax = plt.subplots(figsize=(10, 6))

for cluster_id in sorted(set(cluster_labels)):
    in_cluster = cluster_labels == cluster_id
    ax.scatter(
        logs.index[in_cluster],
        distances[in_cluster],
        label=f"Cluster {cluster_id}",
        alpha=0.65,
    )

ax.scatter(
    logs.index[ml_flags],
    distances[ml_flags],
    color="red",
    marker="x",
    s=80,
    label="ML outlier",
)

threshold = np.quantile(distances, 1 - config.CONTAMINATION)
ax.axhline(threshold, color="red", linestyle="--", label="Outlier cutoff")

ax.set(xlabel="Log row", ylabel="Distance to nearest cluster center",
       title="ML Clusters and Outliers")
ax.legend()
fig.tight_layout()
fig.savefig(output.with_name("ml_scatter.png"))
plt.close(fig)

