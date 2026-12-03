"""The TCP framing of the device link, exercised over a real socket against the simulated device."""
import json
import socket
import threading
import time

import device as dev
from conftest import build, train
from fakehal import FakeHAL
from unasked import Agent, DeviceLink, State, TcpTransport

KEY = b"0123456789abcdef-test-key"


def serve(core, srv, stop):
    """Same framing a device would use, in CPython."""
    conn, _ = srv.accept()
    conn.settimeout(0.01)
    buf = b""
    while not stop.is_set():
        try:
            chunk = conn.recv(4096)
            if not chunk:
                break
            buf += chunk
        except socket.timeout:
            pass
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            msg = json.loads(line.decode())
            payload = b""
            ln = msg.get("len")
            if isinstance(ln, int) and ln > 0:
                while len(buf) < ln:
                    buf += conn.recv(4096)
                payload, buf = buf[:ln], buf[ln:]
            core.handle(msg, payload)
        core.tick()
        for out in core.pop_out():
            conn.sendall((json.dumps(out) + "\n").encode())
    conn.close()


def test_full_intervention_over_tcp_with_streamed_audio():
    hal = FakeHAL(clip_ticks=3)
    core = dev.DeviceCore(hal, KEY)
    srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1)
    stop = threading.Event()
    t = threading.Thread(target=serve, args=(core, srv, stop), daemon=True)
    t.start()
    w = build()
    link = DeviceLink(TcpTransport("127.0.0.1", srv.getsockname()[1]), KEY)
    agent = Agent(w.rules, w.budget, w.records, link.summons, link.grant, link.floor, link.speech)
    pcm = bytes(range(256)) * 40
    assert agent.propose(train(audio=pcm)).status == "summoned"
    deadline = time.time() + 3
    while hal.summons == [] and time.time() < deadline:
        time.sleep(0.01)
    assert hal.summons == ["travel"]
    hal.grant = True
    while agent.step() is not State.EXCHANGE_OPEN and time.time() < deadline:
        time.sleep(0.01)
    assert agent.state is State.EXCHANGE_OPEN and hal.played == [pcm]
    stop.set(); t.join(1); srv.close()
