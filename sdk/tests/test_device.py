"""S.1: the output path. Host SDK on one side, a simulated output device (tests/reference_device) on the other."""
import hashlib
import hmac
import os

import device as dev
import wire as micro_wire
from conftest import build, train
from fakehal import FakeHAL
from unasked import Agent, DeviceLink, GrantSignal, LoopbackTransport, State, wire

KEY = b"0123456789abcdef-test-key"


def rig(key_host=KEY, key_dev=KEY):
    w = build()
    hal = FakeHAL()
    core = dev.DeviceCore(hal, key_dev)
    link = DeviceLink(LoopbackTransport(core), key_host, clock=w.clock)
    agent = Agent(w.rules, w.budget, w.records, link.summons, link.grant, link.floor, link.speech,
                  clock=w.clock)
    return w, hal, core, link, agent


def test_wire_copies_are_identical_and_hmac_is_correct():
    here = os.path.dirname(__file__)
    a = open(os.path.join(here, "..", "src", "unasked", "wire.py")).read()
    b = open(os.path.join(here, "reference_device", "wire.py")).read()
    assert a == b
    for key in (b"k", KEY, b"x" * 100):
        want = hmac.new(key, b"hello|world", hashlib.sha256).hexdigest()
        assert wire.hmac_sha256_hex(key, b"hello|world") == want == micro_wire.hmac_sha256_hex(key, b"hello|world")


def test_T16_happy_path_through_the_device():
    w, hal, core, link, agent = rig()
    assert agent.propose(train(audio="train")).status == "summoned"
    assert hal.summons == ["travel"] and hal.played == []
    agent.step()
    assert hal.played == []                              # no grant yet: silence
    hal.grant = True
    agent.step(); agent.step()
    assert hal.played == ["train"] and agent.state is State.SPEAKING
    for _ in range(8):
        agent.step()
    assert agent.state is State.EXCHANGE_OPEN and core.state == dev.IDLE


def test_T16_unsigned_or_wrongly_signed_commands_do_nothing():
    w, hal, core, link, agent = rig()
    core.handle({"n": 10 ** 15, "c": "summon", "iid": "x", "cat": "", "ttl": 8})          # no mac
    core.handle(wire.sign(b"some-other-key-16bytes", {"n": 10 ** 15, "c": "summon", "iid": "x", "cat": "", "ttl": 8}))
    forged = wire.sign(KEY, {"n": 10 ** 15, "c": "summon", "iid": "x", "cat": "", "ttl": 8})
    forged["ttl"] = 100                                   # tampered after signing
    core.handle(forged)
    assert hal.summons == [] and core.state == dev.IDLE


def test_T16_speak_without_local_grant_is_refused_even_when_validly_signed():
    w, hal, core, link, agent = rig()
    core.handle(wire.sign(KEY, {"n": 1, "c": "summon", "iid": "A", "cat": "", "ttl": 8}))
    core.handle(wire.sign(KEY, {"n": 2, "c": "speak", "iid": "A", "clip": "train"}))
    assert hal.played == []                               # the host alone cannot make it speak
    core.handle(wire.sign(KEY, {"n": 3, "c": "speak", "iid": "B", "clip": "train"}))
    assert hal.played == []


def test_T16_replay_is_ignored():
    w, hal, core, link, agent = rig()
    m = wire.sign(KEY, {"n": 5, "c": "summon", "iid": "A", "cat": "", "ttl": 8})
    core.handle(m)
    hal.t += 9; core.tick()
    core.handle(m)                                        # same counter
    core.handle(wire.sign(KEY, {"n": 6, "c": "summon", "iid": "A", "cat": "", "ttl": 8}))   # same intervention
    assert hal.summons == [None]


def test_device_expires_silently_and_grant_before_summons_does_not_count():
    w, hal, core, link, agent = rig()
    hal.grant = True                                      # pressed before any summons
    agent.propose(train(audio="train"))
    agent.step(); agent.step()
    assert hal.played == []
    hal.t += 9; w.clock.advance(9)
    agent.step(); core.tick()                             # each side expires on its own clock
    assert core.state == dev.IDLE and agent.state is State.IDLE and hal.played == []


def test_device_stop_button_cuts_audio_locally_and_host_abandons():
    w, hal, core, link, agent = rig()
    agent.propose(train("E", audio="train"))
    hal.grant = True
    agent.step(); agent.step()
    hal.stop = True
    core.tick()                                           # device acts without waiting for the host
    assert hal.stopped == 1 and core.state == dev.IDLE
    agent.step()
    assert agent.state is State.IDLE
    assert agent.propose(train("E", audio="train")).clause == "2.3"


def test_device_refuse_button_and_wrong_key():
    w, hal, core, link, agent = rig()
    agent.propose(train(audio="train"))
    hal.stop = True
    agent.step()
    assert agent.state is State.IDLE and hal.played == []
    w2, hal2, core2, link2, agent2 = rig(key_dev=b"a-different-device-key!!")
    agent2.propose(train(audio="train"))
    assert hal2.summons == []                             # device ignores a host it does not share a key with


def test_streamed_audio_is_hash_checked():
    w, hal, core, link, agent = rig()
    pcm = b"\x01\x02" * 400
    agent.propose(train(audio=pcm))
    hal.grant = True
    agent.step(); agent.step()
    assert hal.played == [pcm]
    core2 = dev.DeviceCore(FakeHAL(), KEY)
    core2.handle(wire.sign(KEY, {"n": 1, "c": "summon", "iid": "A", "cat": "", "ttl": 8}))
    core2.hal.grant = True; core2.tick()
    core2.handle(wire.sign(KEY, {"n": 2, "c": "speak", "iid": "A", "len": len(pcm), "sha": wire.sha256_hex(pcm)}),
                 pcm[:-2] + b"\xff\xff")
    assert core2.hal.played == [] and core2.state == dev.IDLE


def test_no_audio_supplied_means_silence_not_an_error_sound():
    w, hal, core, link, agent = rig()
    agent.propose(train())                                # utterance text only; device cannot synthesise
    hal.grant = True
    agent.step(); agent.step()
    assert hal.played == [] and agent.state is State.IDLE


def test_revocation_reaches_the_device_mid_speech():
    w, hal, core, link, agent = rig()
    agent.propose(train(audio="train"))
    hal.grant = True
    agent.step(); agent.step()
    w.ed.revoke("trains")
    agent.step()
    assert hal.stopped == 1 and core.state == dev.IDLE


def test_link_lost_goes_quiet():
    w, hal, core, link, agent = rig()
    agent.propose(train(audio="train"))
    hal.grant = True
    agent.step(); agent.step()
    core.link_lost()
    assert hal.stopped == 1 and core.state == dev.IDLE
