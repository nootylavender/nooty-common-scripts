import re
import subprocess
import sys
import requests

# ==================== CONFIGURATION ====================
# Enter the YouTube channel handle (including the @) and the Twitch username
CHANNEL_HANDLE = "@SourPipe"
TWITCH_CHANNEL = "sour_pipe"
# =======================================================

TWITCH_CHAT_URL = f"https://twitch.tv/moderator/{TWITCH_CHANNEL}/"


def get_live_video_id(handle):
    live_url = f"https://youtube.com/{handle}/live"

    try:
        # Method 1: Check for direct redirect (for currently active livestreams)
        response = requests.head(live_url, allow_redirects=True, timeout=10)
        final_url = response.url

        if "watch?v=" in final_url:
            video_id = final_url.split("watch?v=").split("&")
            print(f"Active livestream found. ID: {video_id}")
            return video_id

        # Method 2: Channel is offline, check the HTML for an upcoming stream
        print("Channel is not live. Searching for an upcoming stream...")
        get_response = requests.get(live_url, timeout=10)
        html_content = get_response.text

        # Search for the videoId inside the page source code
        match = re.search(r'["\']videoId["\']:\s*["\']([^"\']+)["\']', html_content)

        if match:
            video_id = match.group(1)
            print(f"Upcoming stream found. ID: {video_id}")
            return video_id
        else:
            print(
                f"Error: No active or upcoming stream found for channel {handle}."
            )
            return None

    except Exception as e:
        print(f"Network or parsing error: {e}")
        return None


def open_split_chats(yt_video_id):
    # Construct the native YouTube chat popout URL
    yt_chat_url = f"https://youtube.com/live_chat?v={yt_video_id}"
    print("Opening Twitch and YouTube chats in Brave Browser (Flatpak)...")

    try:
        # start_new_session=True fully detaches Brave from this terminal session.
        # This prevents any sub-process errors or logs from leaking into your prompt.
        subprocess.Popen(
            [
                "flatpak",
                "run",
                "com.brave.Browser",
                "--new-window",
                TWITCH_CHAT_URL,
                yt_chat_url,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except FileNotFoundError:
        print("Flatpak not found, falling back to system default browser.")
        import webbrowser

        webbrowser.open(TWITCH_CHAT_URL)
        webbrowser.open(yt_chat_url)

    # Force the Python script to exit immediately after passing the URLs to Brave
    print("Tabs sent to Brave. Closing script.")
    sys.exit(0)


if __name__ == "__main__":
    vid = get_live_video_id(CHANNEL_HANDLE)
    if vid:
        open_split_chats(vid)
