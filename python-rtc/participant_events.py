import asyncio
import time

from videosdk import ParticipantEventHandler, Stream
from vsaiortc.mediastreams import MediaStreamError


def describe(kind: str, frame) -> str:
    if kind == "video":
        return f"{frame.width}x{frame.height} {frame.format.name}"
    return f"{frame.samples} samples, {frame.sample_rate} Hz, {frame.layout.name}"


async def print_frames(participant_id: str, stream: Stream):
    # A stream carries 30 to 50 frames a second, so print one line a second:
    # the latest frame and how many arrived since the last line.
    count, since = 0, time.monotonic()
    try:
        while True:
            frame = await stream.track.recv()
            count += 1
            now = time.monotonic()
            if now - since >= 1:
                print(f"{stream.kind} frame from {participant_id}: "
                      f"{describe(stream.kind, frame)} ({count} frames in {now - since:.1f}s)")
                count, since = 0, now
    except MediaStreamError:
        pass  # the stream ended


class MyParticipantEventHandler(ParticipantEventHandler):
    def __init__(self, participant_id: str):
        super().__init__()
        self.participant_id = participant_id
        self.readers = {}

    def on_stream_enabled(self, stream: Stream):
        print("Participant stream enabled:", self.participant_id, stream.kind)
        self.readers[stream.id] = asyncio.create_task(
            print_frames(self.participant_id, stream))

    def on_stream_disabled(self, stream: Stream):
        print("Participant stream disabled:", self.participant_id, stream.kind)
        reader = self.readers.pop(stream.id, None)
        if reader:
            reader.cancel()

    def on_media_status_changed(self, data):
        print("Participant media status changed:", self.participant_id, data)

    def on_video_quality_changed(self, data):
        print("Participant video quality changed:", self.participant_id, data)
