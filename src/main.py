#main.py

#Import sample logs 
from src.parsers import load_logs
from src.rules import mult_failed_login, unusual_login_time

logs = load_logs("data/sample_logs.csv")

#print logs 
print(logs.head())
print("Total records:", len(logs))
print("Failed logins:", mult_failed_login(logs))
print("Unusual-hour logins:", unusual_login_time(logs))

