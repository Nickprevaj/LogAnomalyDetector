import pandas as pd

from src import config
from src.rules import mult_failed_login, unusual_login_time


def detect_anomalies(logs: pd.DataFrame) -> pd.DataFrame:
    findings = []

    for username, count in mult_failed_login(logs).items():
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

    return pd.DataFrame(
        findings,
        columns=[config.USERNAME_COL, "Rule", "Count"],
    )