#Import pandas library
import pandas as pd
#Import config file
from src import config

def load_logs(file_path):
#Load csv file
    try:
        logs = pd.read_csv(file_path)
        return logs
    except FileNotFoundError:
    pass
