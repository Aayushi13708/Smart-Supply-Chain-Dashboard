import pandas as pd

# ---------------- LOAD DATA ----------------
def load_data(filename):
    df = pd.read_csv(filename)

    df['Entry_Time'] = pd.to_datetime(df['Entry_Time'], format='%H:%M')
    df['Exit_Time'] = pd.to_datetime(df['Exit_Time'], format='%H:%M')

    df['Entry_Time'] = pd.to_datetime("2024-01-01 " + df['Entry_Time'].dt.strftime('%H:%M'))
    df['Exit_Time'] = pd.to_datetime("2024-01-01 " + df['Exit_Time'].dt.strftime('%H:%M'))

    df['Dwell_Time'] = (df['Exit_Time'] - df['Entry_Time']).dt.total_seconds() / 60

    return df


# ---------------- PRIORITY SYSTEM ----------------
def priority_weight(type_):
    if type_ == "Cold":
        return 3
    elif type_ == "Urget":
        return 2
    else:
        return 1


# ---------------- STATION DELAY ----------------
def get_station_delay(df):
    df['Weight'] = df['Type'].apply(priority_weight)
    df['Weighted_Delay'] = df['Dwell_Time'] * df['Weight']

    return df.groupby('Station')['Weighted_Delay'].mean()


# ---------------- BOTTLENECK ----------------
def get_bottleneck(station_delay):
    if len(station_delay) == 0:
        return "No Data"
    return station_delay.idxmax()


# ---------------- TYPE ANALYSIS ----------------
def get_type_delay(df):
    return df.groupby('Type')['Dwell_Time'].mean()