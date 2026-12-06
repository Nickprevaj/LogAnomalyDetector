#Import pandas library
import pandas as pd
#Import config file
from src import config

def load_logs(file_path):
#Load csv file of logs into a pandas dataframe
   try:
      logs = pd.read_csv(file_path) # first line of the csv file is the header
        # first line of file becomes the column names (Timestamp, Username, IP Address, Event, Port)
      return logs # hands table to main.py, where it will be stored in

   except FileNotFoundError:
      pass

 
