"""Message bus (part 1)."""
import csv
import random

import pytest
import simpy

from trafficmas.bus.bus import LOG_FIELDS, MessageBus
from trafficmas.contracts import BROADCAST_VEHICLES, Message


class Inbox:
    def __init__(self, aid):
        self.id = aid
        self.got = []

    def on_message(self, msg):
        self.got.append((msg, msg.sent_at))


def test_bus_latency_and_counting():
    env = simpy.Environment()
    bus = MessageBus(env, random.Random(1), latency=0.5)
    a, b = Inbox("a"), Inbox("b")
    bus.register(a)
    bus.register(b)
    bus.send(Message("a", "b", "INFORM", "status", {"x": 1}))
    env.run(until=0.4)
    assert b.got == []
    env.run(until=0.6)
    assert len(b.got) == 1 and bus.sent == 1 and bus.by_topic["status"] == 1


def test_bus_zone_broadcast_skips_sender():
    env = simpy.Environment()
    bus = MessageBus(env, random.Random(1), latency=0.0)
    agents = [Inbox(f"x{i}") for i in range(3)]
    for ag in agents:
        bus.register(ag, zone="0")
    bus.send(Message("x0", "zone:0", "INFORM", "t"))
    env.run(until=1)
    assert [len(ag.got) for ag in agents] == [0, 1, 1]


def test_bus_loss_drops_messages():
    env = simpy.Environment()
    bus = MessageBus(env, random.Random(3), latency=0.0, loss=0.5)
    a, b = Inbox("a"), Inbox("b")
    bus.register(a)
    bus.register(b)
    for _ in range(1000):
        bus.send(Message("a", "b", "INFORM", "t"))
    env.run(until=1)
    assert 400 < len(b.got) < 600
    assert bus.dropped == 1000 - len(b.got)


def make_bus(**kw):
    env = simpy.Environment()
    kw.setdefault("latency", 0.0)
    return env, MessageBus(env, random.Random(kw.pop("seed", 1)), **kw)


def test_log_is_off_by_default():
    """With no log option set, the bus records nothing."""
    env, bus = make_bus()
    a, b = Inbox("a"), Inbox("b")
    bus.register(a)
    bus.register(b)
    bus.send(Message("a", "b", "INFORM", "t"))
    env.run(until=1)
    assert bus.records == []


def test_log_has_one_row_per_counted_message():
    """Every counted message gets exactly one row; a zone message gets one per receiver
    and a message to an unknown agent gets none."""
    env, bus = make_bus(log=True)
    agents = [Inbox(f"x{i}") for i in range(3)]
    for ag in agents:
        bus.register(ag, zone="0")
    bus.subscribe_vehicle("v1", lambda m: None)
    bus.send(Message("x0", "zone:0", "INFORM", "t"))                  # 2 receivers: x1, x2
    bus.send(Message("x0", "x1", "INFORM", "t"))                      # 1 receiver
    bus.send(Message("x0", BROADCAST_VEHICLES, "INFORM", "t"))        # one radio broadcast
    bus.send(Message("x0", "nobody", "INFORM", "t"))                  # unknown: not counted
    env.run(until=1)
    assert bus.sent == 4
    assert len(bus.records) == bus.sent
    assert sorted(r["receiver"] for r in bus.records) == sorted([BROADCAST_VEHICLES, "x1", "x1", "x2"])


def test_log_records_sent_and_delivery_time():
    """A row holds the send time, the delivery time (send + latency) and the message fields."""
    env, bus = make_bus(latency=0.5, log=True)
    a, b = Inbox("a"), Inbox("b")
    bus.register(a)
    bus.register(b)
    env.run(until=3)
    bus.send(Message("a", "b", "INFORM", "status", conversation="c1"))
    env.run(until=5)
    row = bus.records[0]
    assert row["sent_at"] == pytest.approx(3.0)
    assert row["deliver_at"] == pytest.approx(3.5)
    assert (row["sender"], row["receiver"], row["performative"], row["topic"],
            row["conversation"], row["lost"]) == ("a", "b", "INFORM", "status", "c1", False)


def test_log_delivery_time_respects_jitter():
    """Delivery delays in the log stay within latency and latency + jitter, and vary."""
    env, bus = make_bus(latency=0.5, jitter=1.0, log=True, seed=2)
    a, b = Inbox("a"), Inbox("b")
    bus.register(a)
    bus.register(b)
    for _ in range(50):
        bus.send(Message("a", "b", "INFORM", "t"))
    delays = [r["deliver_at"] - r["sent_at"] for r in bus.records]
    assert all(0.5 <= d <= 1.5 for d in delays)
    assert len(set(delays)) > 1


def test_log_marks_lost_messages():
    """Lost messages are logged as lost, with no delivery time, and match `bus.dropped`."""
    env, bus = make_bus(loss=0.5, log=True, seed=3)
    a, b = Inbox("a"), Inbox("b")
    bus.register(a)
    bus.register(b)
    for _ in range(1000):
        bus.send(Message("a", "b", "INFORM", "t"))
    env.run(until=1)
    lost = [r for r in bus.records if r["lost"]]
    assert len(bus.records) == 1000
    assert len(lost) == bus.dropped
    assert all(r["deliver_at"] is None for r in lost)
    assert all(r["deliver_at"] is not None for r in bus.records if not r["lost"])
    assert len(b.got) == 1000 - len(lost)


def test_log_payload_only_when_requested():
    """The payload column is empty unless `log_payload` is on, then it holds JSON."""
    for flag, expected in ((False, ""), (True, '{"x": 1}')):
        env, bus = make_bus(log=True, log_payload=flag)
        a, b = Inbox("a"), Inbox("b")
        bus.register(a)
        bus.register(b)
        bus.send(Message("a", "b", "INFORM", "t", {"x": 1}))
        assert bus.records[0]["payload"] == expected


def test_log_does_not_change_delivery():
    """Logging must not draw random numbers: same seed, same arrivals in the same order."""
    def run(log):
        env, bus = make_bus(latency=0.2, jitter=0.5, loss=0.3, log=log, seed=7)
        a, b = Inbox("a"), Inbox("b")
        bus.register(a)
        bus.register(b)
        for i in range(200):
            bus.send(Message("a", "b", "INFORM", "t", {"i": i}))
        env.run(until=5)
        return [m.payload["i"] for m, _ in b.got], bus.sent, bus.dropped
    assert run(False) == run(True)


def test_write_log_creates_csv(tmp_path):
    """`write_log` writes the expected header and one CSV row per message, in send order."""
    path = tmp_path / "messages.csv"
    env, bus = make_bus(log_path=str(path))
    a, b = Inbox("a"), Inbox("b")
    bus.register(a)
    bus.register(b)
    bus.send(Message("a", "b", "INFORM", "status"))
    bus.send(Message("b", "a", "REQUEST", "drain"))
    env.run(until=1)
    bus.write_log()
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert reader.fieldnames == list(LOG_FIELDS)
    assert [r["topic"] for r in rows] == ["status", "drain"]


def test_write_log_without_path_does_nothing():
    """Calling `write_log` with no `log_path` is harmless."""
    env, bus = make_bus(log=True)
    bus.write_log()          # no log_path: must not raise
