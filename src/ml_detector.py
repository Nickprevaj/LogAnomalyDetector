import pandas as pd
import numpy as np
from src import config
from sklearn.cluster import KMeans

def build_features(logs: pd.DataFrame):
    timeStamps = pd.to_datetime(logs[config.TIMESTAMP_COL], errors= "coerce")   #converts timestamps to understandable values
    if timeStamps.isna().any():
        raise ValueError("Every entry must have a valid timestamp")

    ports = pd.to_numeric(logs[config.PORT_COL], errors= "coerce")  #converts ports to numeric
    if ports.isna().any():
        raise ValueError("Every entry must have a valid port")

    hour = timeStamps.dt.hour   #takes just the hour value from the previous timestamps df that was made

    failed_event = []   #createsa failed event list to store failed login attempts

    for event in logs[config.EVENT_COL]:    #if failed login appends true to fail_event for that index, keeping track of the entry essentially
        if str(event).strip().upper() == "FAILED":
            failed_event.append(1)  

        else:
            failed_event.append(0)

    
    features = pd.DataFrame({
        "hour_sin": np.sin(2 * np.pi * hour / 24),  #converts times to points on a circle so that hours close to each other appear close on model calcs
        "hour_cos": np.cos(2 * np.pi * hour / 24),
       
       
        "failed_event": failed_event
    }, index = logs.index) #use same row labels as the logs rows when making features data frame

    port_features = pd.get_dummies(ports, prefix="port", dtype= int) #makes columns for each of the ports, if a log uses the port, it gets 1 for that column(port)
    features = pd.concat([features, port_features], axis = 1)   #adds the portfeatures to the features df, axis = 1 is to add columns
    return features


def cluster_logs(features: pd.DataFrame):   #takes features df as input
    model = KMeans(     #create K-means cluster model
        n_clusters = 2,     #model will make 2 groups with similar patterns within the respective groups
        random_state=config.RANDOM_STATE,   #allows rerunning the model to return same result
        n_init="auto"
    )
    labels = model.fit_predict(features)
    distances = model.transform(features).min(axis=1)
    return labels, distances

def flag_anomalies(distances: np.ndarray) -> np.ndarray:
    threshold = np.quantile(distances, 1 - config.CONTAMINATION)
    return distances >= threshold