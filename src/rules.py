from src import config

import pandas as pd

from math import radians, cos, sin, atan2, sqrt


def mult_failed_login(logs):
    failure_counts = {}     #initialize dicts to store usernames with their associated number of failed logins

    for x, row in logs.iterrows():
        event = str(row[config.EVENT_COL]).strip().upper()  #gets the event that happened and universalizes its format

        if event == "FAILED":   #checks if event was a failed login, and counts and stores properly
            username = row[config.USERNAME_COL]
            failure_counts[username] = failure_counts.get(username, 0) + 1


    flagged_users = {}      #take only usernames that are flagged in this dict
    for username, count in failure_counts.items():
        if count >= config.MAX_FAILED_LOGINS:
            flagged_users[username] = count

    return flagged_users



def unusual_login_time(logs):
    timestamps = pd.to_datetime(logs[config.TIMESTAMP_COL], errors = "coerce")      #stores date AND time of each logina attempt
    hour_login = timestamps.dt.hour #stores the hour of each login attempt


    ineligible_logins = (
        timestamps.notna()          #gets the timestamps that arent null
        & (hour_login >= config.UNUSUAL_HOUR_START)     #ANDS it with the times that are between unusual hours to flag them to put into different dict
        & (hour_login < config.UNUSUAL_HOUR_END)

    )

    return logs.loc[ineligible_logins, config.USERNAME_COL].value_counts().to_dict()  #returns a dict of usernames and their number of logins during unusual hours

def unusual_port(logs):
    port = pd.to_numeric(logs[config.PORT_COL], errors = "coerce") #stores the ports themselves in a new var

    unusual = ~port.isin(config.USUAL_PORTS)
    unusual_rows = logs.loc[unusual, [config.USERNAME_COL]].copy()  #keeps the usernames that had flagged ports
    unusual_rows[config.PORT_COL] = port.loc[unusual]   #now adds the unusual ports themselves

    return unusual_rows.groupby(config.USERNAME_COL)[config.PORT_COL].apply(list).to_dict() #turns the unusual rows into a dictionary that has the usernmaes and their associated unusual ports

def distance_km(lat1, lon1, lat2, lon2):    #uses haversine formula to calculate the distance between coordinates
    earth_radius = 6371

    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2]) #converts from decimal to radians
    lat_diff = lat2- lat1
    lon_diff = lon2- lon1

    a = sin(lat_diff / 2) ** 2 + cos(lat1) * cos(lat2) * sin(lon_diff / 2) ** 2 #haversine formula, distance between two coordinate points on sphere
    d = earth_radius * atan2(sqrt(a), sqrt(1-a)) * 2
   
    return d

def impossible_travel(logs):
    successful = logs.loc[
        logs[config.EVENT_COL].astype(str).str.strip().str.upper().eq("SUCCESS")
    ].copy()    #convert event column all into one format and then save only those that succesfully logged in

    successful[config.TIMESTAMP_COL] = pd.to_datetime(
        successful[config.TIMESTAMP_COL], errors = "coerce"
    )

    for column in (config.LATITUDE_COL, config.LONGITUDE_COL):  #converts lat and lon to numeric vals
        successful[column] = pd.to_numeric(successful[column], errors = "coerce")


    required = [
        config.TIMESTAMP_COL,
        config.LATITUDE_COL,
        config.LONGITUDE_COL,
    ]
    if successful[required].isna().any().any(): #if no time/loc, error
        raise ValueError("Successful logins require valid timestamps and coordinates")

    successful = successful.sort_values(    
        [config.USERNAME_COL, config.TIMESTAMP_COL]
    )

    flagged_users = {}

    for username, user_logs in successful.groupby(config.USERNAME_COL): #groups the logs based on username for easy comparison
        previous = None #for the first log there is no previous

        for x, current in user_logs.iterrows(): #goes through the rows for a user
            if previous is not None:    #for any log after first for a user calculate time between logins
                elapsed_hours = (
                    current[config.TIMESTAMP_COL] - previous[config.TIMESTAMP_COL]
                ).total_seconds() / 3600

                if elapsed_hours > 0:   #if there is any elapsed time calculate the distances between the login locations
                    distance = distance_km(
                        previous[config.LATITUDE_COL],
                        previous[config.LONGITUDE_COL],
                        current[config.LATITUDE_COL],
                        current[config.LONGITUDE_COL],
                    )

                    speed = distance / elapsed_hours    #calculate how fast for this location change to happen

                    if speed > config.MAX_TRAVEL_SPEED_KMH: #if faster than specified limit they are flagged
                        flagged_users[username] = flagged_users.get(username, 0) + 1    #increments total amount of impossible travel occurences for a user
            previous = current  #now sets the old current as previous

    return flagged_users