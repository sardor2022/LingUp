import requests
from django.conf import settings


def upload_stream_to_bunny(file_obj, title):
    headers = {
        "AccessKey": settings.BUNNY_STREAM_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    create_url = f"{settings.BUNNY_STREAM_URL}/library/{settings.BUNNY_STREAM_LIBRARY_ID}/videos"
    payload = {"title": title}

    try:
        response = requests.post(create_url, json=payload, headers=headers)
        response.raise_for_status()
        video_data = response.json()
        video_id = video_data['guid']
    except requests.RequestException as e:
        raise Exception(f"Failed to create video in Bunny: {str(e)}")

    upload_url = f"{create_url}/{video_id}"

    upload_headers = headers.copy()
    upload_headers["Content-Type"] = "application/octet-stream"

    try:
        response = requests.put(upload_url, data=file_obj, headers=upload_headers)
        response.raise_for_status()
    except requests.RequestException as e:
        raise Exception(f"Failed to upload video content: {str(e)}")

    return video_id