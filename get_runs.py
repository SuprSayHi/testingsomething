import requests
from datetime import datetime
from zoneinfo import ZoneInfo


URL = "https://goop-group-default-rtdb.firebaseio.com/leaderboards/onemorerun/all/.json"
response = requests.get(URL)

data = response.json()

for run in data:
    time = data[run]["t"]
    dt = datetime.fromtimestamp(time / 1000, tz=ZoneInfo("America/New_York"))
    print(data[run]["n"] + " - " + dt.strftime("%A, %B %d, %Y at %I:%M %p"))
    