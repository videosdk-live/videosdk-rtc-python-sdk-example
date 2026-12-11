from videosdk import Participant, MeetingEventHandler
from participant_events import MyParticipantEventHandler


class MyMeetingEventHandler(MeetingEventHandler):
    def __init__(self, on_left=None):
        super().__init__()
        self.on_left = on_left

    def on_error(self, data):
        print("Meeting Error: ", data)

    def on_meeting_joined(self, data):
        print("Meeting joined")

    def on_meeting_left(self, data):
        print("Meeting left")
        if self.on_left:
            self.on_left()

    def on_participant_joined(self, participant: Participant):
        print("Participant joined:", participant.display_name)
        participant.add_event_listener(
            MyParticipantEventHandler(participant_id=participant.id))

    def on_participant_left(self, participant):
        print("Participant left:", participant)

    def on_speaker_changed(self, data):
        print("Speaker changed:", data)

    def on_meeting_state_change(self, data):
        print("Meeting state changed:", data)
