import requests
import json
import datetime as dt
import os
import re

TOKEN = os.getenv("BEARER_TOKEN")


def get_recording_list(from_date, to_date, max=100):
    url = "https://webexapis.com/v1/recordings"

    query = {
        "from": from_date.astimezone(dt.timezone.utc).isoformat(timespec="seconds"),
        "to": to_date.astimezone(dt.timezone.utc).isoformat(timespec="seconds"),
        "max": max,
    }
    
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/json;charset=UTF-8",
    }

    response = requests.get(url, headers=headers, params=query)

    if response.status_code == 200:
        match = re.search(r"<([^>]+)>", response.headers.get("link", ""))
        if match:
            print(match.group(1))
        return response.json()
    else:
        print(f"Error fetching recordings: {response.status_code}")
        return {"error": response.status_code, "message": response.text}


if __name__ == "__main__":
    from_date = dt.datetime(2018, 1, 1)
    to_date = dt.datetime.now()
    recordings = get_recording_list(from_date, to_date, 100)

    with open("recordings.json", "w") as f:
        json.dump(recordings, f, ensure_ascii=False)
