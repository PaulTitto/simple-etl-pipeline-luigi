import pandas as pd
def current_time():
    current_timestamp = pd.Timestamp.now()

    formated_time = current_timestamp.strftime("%Y-%m-%d %H:%M:%S")
    return  formated_time