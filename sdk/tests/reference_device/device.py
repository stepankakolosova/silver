# Simulated output device (Profile P1), used by the tests. Not firmware: it has never run on a board.
#
# The device is deliberately distrustful. It produces a summons or speech only
# when ALL of these hold (S.1):
#   1. the command is signed with the shared key and its counter is fresh
#   2. the command names the intervention the device itself summoned
#   3. for speech: the grant button ON THIS DEVICE was pressed for that summons
# The stop button cuts audio locally at once, without asking the host (6.1, 6.2).
import wire

IDLE = 0
SUMMONED = 1
GRANTED = 2
PLAYING = 3


class DeviceCore:
    def __init__(self, hal, key, max_ttl=120, grant_window=15, max_audio=640000):
        self.hal = hal
        self.key = key
        self.max_ttl = max_ttl
        self.grant_window = grant_window
        self.max_audio = max_audio
        self.state = IDLE
        self.iid = None
        self.deadline = 0
        self._n_in = 0
        self._n_out = 0
        self._seen = []      # recent intervention ids: never summon twice for one
        self._out = []

    # ---- commands from the host ---------------------------------------
    def handle(self, msg, payload=b""):
        try:
            self._handle(msg, payload)
        except Exception:
            self._quiet()

    def _handle(self, msg, payload):
        if not isinstance(msg, dict) or not wire.verify(self.key, msg):
            return
        n = msg.get("n")
        if not isinstance(n, int) or n <= self._n_in:
            return
        self._n_in = n
        c = msg.get("c")
        iid = msg.get("iid")
        if not isinstance(iid, str) or not iid:
            return

        if c == "summon":
            ttl = msg.get("ttl")
            if self.state != IDLE or iid in self._seen:
                return
            if not isinstance(ttl, int) or ttl < 1 or ttl > self.max_ttl:
                return
            self._seen.append(iid)
            if len(self._seen) > 32:
                self._seen.pop(0)
            self.iid = iid
            self.deadline = self.hal.now_s() + ttl
            self.state = SUMMONED
            self.hal.clear_buttons()          # a press before the summons is not a grant
            self.hal.play_summons(msg.get("cat") or None)   # once, fixed (5.8)

        elif c == "speak":
            if self.state != GRANTED or iid != self.iid:
                return                        # no local grant: no speech (5.2)
            clip = msg.get("clip")
            ln = msg.get("len")
            ok = False
            if isinstance(clip, str) and clip:
                ok = self.hal.start_clip(clip)
            elif isinstance(ln, int) and 0 < ln <= self.max_audio:
                if len(payload) == ln and wire.sha256_hex(payload) == msg.get("sha"):
                    ok = self.hal.start_pcm(payload)
            if ok:
                self.state = PLAYING
            else:
                self._quiet()

        elif c == "stop":
            if iid == self.iid:
                self._quiet()                 # revocation or host-side failure

    # ---- local time, buttons and audio --------------------------------
    def tick(self):
        try:
            self._tick()
        except Exception:
            self._quiet()

    def _tick(self):
        if self.state == IDLE:
            return
        now = self.hal.now_s()
        if self.state == SUMMONED:
            if now >= self.deadline:
                self._quiet()                 # silent expiry (2.1)
            elif self.hal.stop_pressed():
                self._emit("refuse")
                self._quiet()
            elif self.hal.grant_pressed():
                self.state = GRANTED
                self.deadline = now + self.grant_window
                self._emit("grant")
        elif self.state == GRANTED:
            if now >= self.deadline or self.hal.stop_pressed():
                self._quiet()
        elif self.state == PLAYING:
            if self.hal.stop_pressed():
                self.hal.stop_audio()
                self._emit("stop")
                self._quiet()
            else:
                self.hal.audio_pump()
                if not self.hal.audio_busy():
                    self._emit("done")
                    self._quiet()

    def link_lost(self):
        """The host went away. Without it revocation cannot reach us: go quiet."""
        self._quiet()

    def pop_out(self):
        out = self._out
        self._out = []
        return out

    def _emit(self, event):
        self._n_out = max(self._n_out, self._n_in) + 1
        self._out.append(wire.sign(self.key, {"n": self._n_out, "e": event, "iid": self.iid}))

    def _quiet(self):
        try:
            self.hal.stop_audio()
        except Exception:
            pass
        self.state = IDLE
        self.iid = None
