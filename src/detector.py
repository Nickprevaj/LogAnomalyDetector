import pandas as pd

from src import config
from src.rules import mult_failed_login, unusual_login_time, unusual_port, impossible_travel
from src.ml_detector import build_features, cluster_logs, flag_anomalies


def detect_anomalies(logs: pd.DataFrame) -> pd.DataFrame:
    findings = []   #creates findings df

    for username, count in mult_failed_login(logs).items(): #for loops for each of the rules to store results in findings df
        findings.append({
            config.USERNAME_COL: username,
            "Rule": "Multiple failed logins",
            "Count": count,
        })

    for username, count in unusual_login_time(logs).items():
        findings.append({
            config.USERNAME_COL: username,
            "Rule": "Unusual login time",
            "Count": count,
        })

    for username, ports in unusual_port(logs).items():
        findings.append({
            config.USERNAME_COL: username,
            "Rule": "Unusual port",
            "Count": len(ports),    
            "Ports": ", ".join(str(port) for port in ports) #gets the port itself, only applicable for when true, for other cases where not unusual port, display NaN

        })
    for username, count in impossible_travel(logs).items():
        findings.append({
            config.USERNAME_COL: username,
            "Rule": "Impossible Travel",
            "Count": count,
        })

    features = build_features(logs)
    x, distances = cluster_logs(features)
    ml_flag = flag_anomalies(distances)
    

    for username, count in logs.loc[ml_flag, config.USERNAME_COL].value_counts().items():
        findings.append({
            config.USERNAME_COL: username,
            "Rule": "ML Clustering Outlier",                
            "Count": count,
        })

    return pd.DataFrame(    
        findings,
        columns=[config.USERNAME_COL, "Rule", "Count", "Ports"], #creates all the headers that will be used in df
    )

def detect_anomaly_events(logs: pd.DataFrame):
    features = build_features(logs)
    _, distances = cluster_logs(features)
    report = logs.copy()
    report["ML Distance"] = distances
    report["ML Outlier"] = flag_anomalies(distances)

    return report.loc[report["ML Outlier"]].copy()