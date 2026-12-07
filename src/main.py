#main.py

#Import sample logs 
from src.parsers import load_logs
from src.rules import mult_failed_login, unusual_login_time, unusual_port
from src.detector import detect_anomalies


logs = load_logs("data/sample_logs_with_locations.csv")

#print logs 
print(logs.head())
print("Total records:", len(logs))


anomalies = detect_anomalies(logs)
print(anomalies)
