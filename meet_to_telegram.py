import os
import io
import json
import requests
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2 import service_account

# ---------- الإعدادات من Environment Variables ----------
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
FOLDER_ID = os.getenv("FOLDER_ID")

# تحميل Google Credentials من Environment Variable
google_creds_json = os.getenv("GOOGLE_CREDENTIALS")
creds_dict = json.loads(google_creds_json)
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
creds = service_account.Credentials.from_service_account_info(
    creds_dict, scopes=SCOPES
)
drive_service = build("drive", "v3", credentials=creds)

def download_and_send(file_id, file_name):
    try:
        request = drive_service.files().get_media(fileId=file_id)
        safe_name = file_name.replace("/", "_").replace("\\", "_")
        fh = io.FileIO(safe_name, "wb")
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"Downloading {file_name} {int(status.progress() * 100)}%.")

        # إرسال الفيديو لتليجرام
        with open(safe_name, "rb") as video:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
            resp = requests.post(url, data={"chat_id": CHAT_ID}, files={"video": video})
            print("Sent to Telegram:", resp.text)

    except Exception as e:
        print("Error:", e)

def main():
    query = f"'{FOLDER_ID}' in parents and trashed=false"
    results = drive_service.files().list(q=query, fields="files(id, name)").execute()
    items = results.get("files", [])

    if not items:
        print("No files found.")
    else:
        for item in items:
            print("Processing:", item["name"])
            download_and_send(item["id"], item["name"])

if __name__ == "__main__":
    main()
