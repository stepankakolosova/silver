class FakeHAL:
    """Stands in for a device's hardware layer so the simulated output device runs on a laptop."""

    def __init__(self, clip_ticks=5, clips=("medication", "train")):
        self.t = 0.0
        self.grant = False
        self.stop = False
        self.summons = []
        self.played = []
        self.stopped = 0
        self._left = 0
        self.clip_ticks = clip_ticks
        self.clips = set(clips)

    def now_s(self):
        return self.t

    def clear_buttons(self):
        self.grant = self.stop = False

    def grant_pressed(self):
        v, self.grant = self.grant, False
        return v

    def stop_pressed(self):
        v, self.stop = self.stop, False
        return v

    def play_summons(self, category):
        self.summons.append(category)

    def start_clip(self, name):
        if name not in self.clips:
            return False
        self.played.append(name)
        self._left = self.clip_ticks
        return True

    def start_pcm(self, data):
        self.played.append(bytes(data))
        self._left = self.clip_ticks
        return True

    def audio_pump(self):
        if self._left:
            self._left -= 1

    def audio_busy(self):
        return self._left > 0

    def stop_audio(self):
        if self._left:
            self.stopped += 1
        self._left = 0
