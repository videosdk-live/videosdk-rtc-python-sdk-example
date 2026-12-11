import asyncio
import contextlib
import os

# Before the SDK import: its first load in a new environment can take
# about 30 seconds (macOS scans each new native library once).
print("Loading VideoSDK, please wait...", flush=True)

from videosdk import MeetingConfig, VideoSDK
from meeting_events import MyMeetingEventHandler
import dotenv
dotenv.load_dotenv()

VIDEOSDK_TOKEN = os.getenv("VIDEOSDK_TOKEN")
MEETING_ID = os.getenv("MEETING_ID")
NAME = os.getenv("NAME") or "VideoSDK Python"


async def main():

    meeting_config = MeetingConfig(
        meeting_id=MEETING_ID, name=NAME, mic_enabled=True, webcam_enabled=True, token=VIDEOSDK_TOKEN)

    # Created inside the running event loop, which the SDK takes for its connection.
    meeting = VideoSDK.init_meeting(**meeting_config)

    left = asyncio.Event()
    meeting.add_event_listener(MyMeetingEventHandler(on_left=left.set))

    print("initialized meeting with ID:", meeting.id)

    # "Meeting joined" or "Meeting Error" is printed by the event handler.
    await meeting.async_join()

    try:
        # Stay in the meeting until Ctrl-C.
        await asyncio.Event().wait()
    finally:
        # Leave properly, so the others see this participant go at once.
        meeting.leave()
        with contextlib.suppress(TimeoutError):
            await asyncio.wait_for(left.wait(), timeout=5)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
