import requests
import json
import os
from tqdm.auto import tqdm
import shutil
import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BEARER_TOKEN")


def download_recording(recording_id, output_dir):
    url = f"https://webexapis.com/v1/recordings/{recording_id}"

    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/json;charset=UTF-8",
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        recording_info = response.json()

        videourl = recording_info["temporaryDirectDownloadLinks"][
            "recordingDownloadLink"
        ]

        videostream = requests.get(videourl, stream=True)
        filename = f"{recording_id}_{recording_info['topic']}.mp4"

        if videostream.status_code == 200:
            videosize = int(videostream.headers.get("Content-Length", 0))

            with tqdm.wrapattr(
                videostream.raw,
                "read",
                total=videosize,
                desc=f"Downloading {recording_id}",
            ) as stream:
                with open(os.path.join(output_dir, f"{recording_id}.mp4"), "wb") as f:
                    shutil.copyfileobj(stream, f)

        else:
            raise ValueError(f"Failed to fetch video stream: {videostream.status_code}")

    else:
        raise ValueError("No download link found in recording info.")


if __name__ == "__main__":
    output_dir = "recordings"  # Directory to save recordings

    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    with open("recordings.json", "r") as f:
        recording_list = json.load(f)["items"]

    for recording in recording_list[:2]:
        recording_id = recording["id"]
        topic = recording["topic"]
        logger.info(f"Downloading: {recording_id} | {topic}")

        try:
            download_recording(recording_id, output_dir)
        except Exception as e:
            logger.error(f"Failed to download recording {recording_id}: {e}")
            logger.error(f"Skipping: {recording_id}")
            continue

        logger.info(f"Completed: {recording_id} | {topic}")
