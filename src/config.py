#Purpose: store projects shared settings and constants 
INPUT_FILE = "data/sample_logs_with_locations.csv"
OUTPUT_FILE = "output/anomaly_report.csv"

#CSV column names
TIMESTAMP_COL = "Timestamp"
USERNAME_COL = "Username"
IP_COL = "IP Address"
EVENT_COL = "Event"
PORT_COL = "Port"
LATITUDE_COL = "Latitude"
LONGITUDE_COL = "Longitude"
MAX_TRAVEL_SPEED_KMH = 900

#Detection thresholds
MAX_FAILED_LOGINS = 5
UNUSUAL_HOUR_START = 0
UNUSUAL_HOUR_END = 5
USUAL_PORTS = 22, 443

#Machine learning settings
CONTAMINATION = 0.05 #estimated 5% of logs are anomolies 
RANDOM_STATE = 42 #controls randomization 


