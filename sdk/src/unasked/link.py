"""Host side of the authenticated link to an output device (S.1).

A simulated output device in tests/reference_device is the other end in the tests. Every command is
signed with a key shared between this SDK and the device, carries a strictly
increasing counter, and names the intervention it belongs to. The device also
refuses to speak unless its own grant button was pressed for that intervention,
so a forged or replayed command cannot produce speech on its own.
"""
from __future__ import annotations

import json
import math
import socket
import time
from typing import Any, Callable, List, Optional

from . import wire
from .adapters import FloorSignal, GrantSignal


class LoopbackTransport:
    """Wires the host directly to a DeviceCore instance in the same process."""

    def __init__(self, device: Any) -> None:
        self.device = device
        self._inbox: List[dict] = []

    def send(self, msg: dict, payload: bytes = b"") -> None:
        self.device.handle(json.loads(json.dumps(msg)), payload)

    def poll(self) -> Optional[dict]:
        self.device.tick()
        self._inbox.extend(self.device.pop_out())
        return self._inbox.pop(0) if self._inbox else None


class TcpTransport:
    """JSON lines over TCP. A command with a "len" field is followed by that
    many raw bytes of audio."""

    def __init__(self, host: str, port: int = 7340, timeout: float = 5.0) -> None:
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.setblocking(False)
        self._buf = b""

    def send(self, msg: dict, payload: bytes = b"") -> None:
        data = (json.dumps(msg) + "\n").encode() + payload
        self._sock.setblocking(True)
        try:
            self._sock.sendall(data)
        finally:
            self._sock.setblocking(False)

    def poll(self) -> Optional[dict]:
        try:
            chunk = self._sock.recv(4096)
            if chunk == b"":
                raise ConnectionError("device closed the connection")
            self._buf += chunk
        except BlockingIOError:
            pass
        if b"\n" in self._buf:
            line, self._buf = self._buf.split(b"\n", 1)
            try:
                return json.loads(line.decode())
            except Exception:
                return None
        return None

    def close(self) -> None:
        self._sock.close()


class DeviceLink:
    """Presents one device as the four adapters the Agent needs.

        link = DeviceLink(TcpTransport("192.168.1.50"), key=b"...")
        agent = Agent(..., summons=link.summons, grant=link.grant,
                      floor=link.floor, speech=link.speech)
    """

    def __init__(self, transport: Any, key: bytes, clock: Callable[[], float] = time.time) -> None:
        if not isinstance(key, (bytes, bytearray)) or len(key) < 16:
            raise ValueError("key must be at least 16 bytes")
        self._t, self._key, self._clock = transport, bytes(key), clock
        self._n_out = 0
        self._n_in = 0
        self._iid = None  # type: Optional[str]
        self._grant_sig = GrantSignal.NONE
        self._floor_sig = FloorSignal.NONE
        self._speaking = False
        self.summons = _Summons(self)
        self.grant = _Grant(self)
        self.floor = _Floor(self)
        self.speech = _Speech(self)

    def _send(self, msg: dict, payload: bytes = b"") -> None:
        self._n_out = max(self._n_out + 1, int(self._clock() * 1000))
        msg = dict(msg)
        msg["n"] = self._n_out
        self._t.send(wire.sign(self._key, msg), payload)

    def _pump(self) -> None:
        while True:
            msg = self._t.poll()
            if msg is None:
                return
            if not isinstance(msg, dict) or not wire.verify(self._key, msg):
                continue                                   # unauthenticated: ignored
            n = msg.get("n")
            if not isinstance(n, int) or n <= self._n_in:
                continue                                   # replayed or out of order
            self._n_in = n
            if msg.get("iid") != self._iid:
                continue                                   # about some other intervention
            e = msg.get("e")
            if e == "grant":
                self._grant_sig = GrantSignal.GRANT
            elif e == "refuse":
                self._grant_sig = GrantSignal.REFUSE
            elif e == "stop":
                self._floor_sig = FloorSignal.STOP
                self._speaking = False
            elif e == "done":
                self._speaking = False


class _Summons:
    def __init__(self, link: DeviceLink) -> None:
        self._l = link

    def emit(self, category, intervention_id, expires_in) -> None:
        l = self._l
        l._iid = intervention_id
        l._grant_sig, l._floor_sig, l._speaking = GrantSignal.NONE, FloorSignal.NONE, False
        l._send({"c": "summon", "iid": intervention_id, "cat": category or "",
                 "ttl": int(math.ceil(expires_in))})


class _Grant:
    def __init__(self, link: DeviceLink) -> None:
        self._l = link

    def arm(self, intervention_id) -> None:
        self._l._grant_sig = GrantSignal.NONE

    def poll(self) -> GrantSignal:
        self._l._pump()
        sig, self._l._grant_sig = self._l._grant_sig, GrantSignal.NONE
        return sig


class _Floor:
    modalities = frozenset({"button"})
    distinguishes_backchannels = False

    def __init__(self, link: DeviceLink) -> None:
        self._l = link

    def arm(self, intervention_id) -> None:
        self._l._floor_sig = FloorSignal.NONE

    def poll(self) -> FloorSignal:
        self._l._pump()
        return self._l._floor_sig


class _Speech:
    def __init__(self, link: DeviceLink) -> None:
        self._l = link

    def start(self, utterance, audio, intervention_id) -> None:
        l = self._l
        if isinstance(audio, str) and audio:
            l._send({"c": "speak", "iid": intervention_id, "clip": audio})
        elif isinstance(audio, (bytes, bytearray)) and audio:
            audio = bytes(audio)
            l._send({"c": "speak", "iid": intervention_id, "len": len(audio),
                     "sha": wire.sha256_hex(audio)}, audio)
        else:
            raise ValueError("this device cannot synthesise speech: set Candidate.audio "
                             "to a clip name or to 16 kHz mono 16-bit PCM bytes")
        l._speaking = True

    def is_speaking(self) -> bool:
        self._l._pump()
        return self._l._speaking

    def stop(self) -> None:
        l = self._l
        if l._iid is not None:
            try:
                l._send({"c": "stop", "iid": l._iid})
            finally:
                l._speaking = False


def load_wav_pcm(path: str) -> bytes:
    """Read a WAV file and return raw PCM, insisting on 16 kHz mono 16-bit."""
    import wave
    with wave.open(path, "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (16000, 1, 2):
            raise ValueError("expected 16 kHz, mono, 16-bit WAV")
        return w.readframes(w.getnframes())
