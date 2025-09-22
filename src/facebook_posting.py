import os
import requests
import time

def upload_and_publish_reel(video_path: str, caption: str, ig_account_id: str, access_token: str,
                            api_version: str = "v23.0", wait_live: bool = True,
                            max_retries: int = 25, delay: int = 30) -> str:
    """
    Uploads a local MP4 as a Reel to Instagram.

    Args:
        video_path: Path to local MP4 file
        caption: Caption for the Reel
        ig_account_id: Instagram Business/Creator Account ID
        access_token: Instagram/Facebook API access token
        api_version: Graph API version
        wait_live: Whether to poll the status until FINISHED and then PUBLISHED
        max_retries: Max polling attempts
        delay: Seconds between polling attempts

    Returns:
        Instagram Media ID (str) if published successfully
    """
    RU_UPLOAD_HOST = "https://rupload.facebook.com/ig-api-upload"
    file_size = os.path.getsize(video_path)

    # -------------------------------
    # Step 1: Create media container
    # -------------------------------
    graph_api_url = f"https://graph.facebook.com/{api_version}/{ig_account_id}/media"
    payload = {
        "media_type": "REELS",
        "caption": caption,
        "upload_type": "resumable",
        "access_token": access_token
    }

    response = requests.post(graph_api_url, json=payload)
    data = response.json()
    if "id" not in data:
        raise Exception(f"Error creating media container: {data}")

    container_id = data["id"]
    print("Media container created:", container_id)

    # -------------------------------
    # Step 2: Upload video to rupload
    # -------------------------------
    headers = {
        "Authorization": f"OAuth {access_token}",
        "offset": "0",
        "file_size": str(file_size),
        "Content-Type": "application/octet-stream"
    }
    upload_url = f"{RU_UPLOAD_HOST}/{api_version}/{container_id}"

    with open(video_path, "rb") as f:
        response = requests.post(upload_url, headers=headers, data=f.read())

    upload_data = response.json() if response.headers.get("Content-Type") == "application/json" else {}
    if not upload_data.get("success", True):
        raise Exception(f"Video upload failed: {upload_data}")

    print("Video uploaded successfully")

    # -------------------------------
    # Step 3: Wait for processing
    # -------------------------------
    status_url = f"https://graph.facebook.com/{api_version}/{container_id}?fields=status_code&access_token={access_token}"
    for attempt in range(max_retries):
        resp = requests.get(status_url)
        status_data = resp.json()
        status = status_data.get("status_code")

        print(f"[Processing check {attempt+1}/{max_retries}] Status: {status}")

        if status == "FINISHED":
            print("Video processing complete, ready to publish.")
            break
        elif status == "ERROR":
            raise Exception(f"Video processing failed: {status_data}")
        time.sleep(delay)
    else:
        raise TimeoutError("Video was not ready for publishing in time.")

    # -------------------------------
    # Step 4: Publish the container
    # -------------------------------
    publish_url = f"https://graph.facebook.com/{api_version}/{ig_account_id}/media_publish"
    publish_payload = {
        "creation_id": container_id,
        "access_token": access_token
    }

    response = requests.post(publish_url, data=publish_payload)
    publish_data = response.json()
    if "id" not in publish_data:
        raise Exception(f"Error publishing Reel: {publish_data}")

    reel_id = publish_data["id"]
    print("Reel published successfully:", reel_id)

    # -------------------------------
    # Step 5: Optionally wait until Reel is live
    # -------------------------------
    if wait_live:
        for attempt in range(max_retries):
            resp = requests.get(status_url)
            status_data = resp.json()
            status = status_data.get("status_code")
            print(f"[Publish check {attempt+1}/{max_retries}] Status: {status}")

            if status == "PUBLISHED":
                print("Reel is live!")
                break
            time.sleep(delay)

    return reel_id
