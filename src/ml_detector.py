import pandas as pd
import numpy as np
from src import config
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from src.rules import distance_km

def build_features(logs: pd.DataFrame):
    timeStamps = pd.to_datetime(logs[config.TIMESTAMP_COL], errors= "coerce")   #converts timestamps to understandable values
    if timeStamps.isna().any(): #checks if any empty timestamp
        raise ValueError("Every entry must have a valid timestamp")

    ports = pd.to_numeric(logs[config.PORT_COL], errors= "coerce")  #converts ports to numeric
    if ports.isna().any():  #checks for any empty port log
        raise ValueError("Every entry must have a valid port")

    hour = timeStamps.dt.hour   #takes just the hour value from the previous timestamps df that was made

    failed_event = []
    successful_indices = []

    for index, event in logs[config.EVENT_COL].items(): 
        normalized_event = str(event).strip().upper()   #creates a universal version of the events, such as FAILED and SUCCESS
        failed_event.append(1 if normalized_event == "FAILED" else 0)   #adds a 1 to list for that username for failed

        if normalized_event == "SUCCESS":
            successful_indices.append(index)  #takes all the successful login attempts for later use

    successful = logs.loc[successful_indices].copy()    #uses previous found indices and stores their logs in new df
    successful[config.TIMESTAMP_COL] = timeStamps.loc[successful.index] #gets their timestamps
    successful = successful.sort_values(    #sorts the new df based on username, then based on time
        [config.USERNAME_COL, config.TIMESTAMP_COL]
    )

    for column in (config.LATITUDE_COL, config.LONGITUDE_COL):  
        successful[column] = pd.to_numeric(successful[column], errors = "coerce") #converst coordinate values to numeric values isntead of text

    coordinates = [config.LATITUDE_COL, config.LONGITUDE_COL]
    if successful[coordinates].isna().any().any():  #checks if there are any missing values and which columns they are in
        raise ValueError("Coordinates required for logins")

    by_user = successful.groupby(config.USERNAME_COL)   #puts the logs into groups based on user
    successful["previous_timestamp"] = by_user[config.TIMESTAMP_COL].shift()    #moves time and coordinates down a row for the user and sets previous
    successful["previous_latitude"] = by_user[config.LATITUDE_COL].shift()  
    successful["previous_longitude"] = by_user[config.LONGITUDE_COL].shift()

    successful["hours_elapsed"]=(
        successful[config.TIMESTAMP_COL] - successful["previous_timestamp"]
    ).dt.total_seconds().div(3600)  #converts from seconds to hours

    successful["distance_crossed"] = successful.apply(
        lambda row: (
            distance_km(    #calls haversine formulas on coordinates
                row["previous_latitude"],
                row["previous_longitude"],
                row[config.LATITUDE_COL],
                row[config.LONGITUDE_COL],
            )
    
        if pd.notna(row["previous_latitude"])   #if the previous value is present, calculates, else it sets distance crossed to 0
        else 0.0
        ),
        axis=1,
    )
        
    
    features = pd.DataFrame({
        "hour_sin": np.sin(2 * np.pi * hour / 24),  #converts times to points on a circle so that hours close to each other appear close on model calcs
        "hour_cos": np.cos(2 * np.pi * hour / 24),
       
       
        "failed_event": failed_event
    }, index = logs.index) #use same row labels as the logs rows when making features data frame

    port_features = pd.get_dummies(ports, prefix="port", dtype= int) #makes columns for each of the ports, if a log uses the port, it gets 1 for that column(port)
    features = pd.concat([features, port_features], axis = 1)   #adds the portfeatures to the features df, axis = 1 is to add columns
    features["hours_elapsed"] = (
        successful["hours_elapsed"].reindex(logs.index).fillna(0)   #if any missing values, set as 0
    )

    features["distance_crossed"]=(
        successful["distance_crossed"].reindex(logs.index).fillna(0) #fills distance crossed to 0 for first value essentially

    )

    travel_columns = ["hours_elapsed", "distance_crossed"]
    features[travel_columns] = StandardScaler().fit_transform(  #scales travel info so they don't overwhelm the other rules
        features[travel_columns]
    )
    return features


def cluster_logs(features: pd.DataFrame):   #takes features df as input
    model = KMeans(     #create K-means cluster model
        n_clusters = 2,     #model will make 2 groups with similar patterns within the respective groups
        random_state=config.RANDOM_STATE,   #allows rerunning the model to return same result
        n_init="auto"
    )
    labels = model.fit_predict(features) #fits k-means to the data built
    distances = model.transform(features).min(axis=1) #calculates distance of a log to the center of a cluster
    return labels, distances

def flag_anomalies(distances: np.ndarray):
    threshold = np.quantile(distances, 1 - config.CONTAMINATION) #returns 95th percentile distance
    return distances >= threshold