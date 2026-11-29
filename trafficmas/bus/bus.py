"""Message bus between agents, with configurable latency and message loss."""
from __future__ import annotations

import csv
import json
import random
from collections import Counter
from collections.abc import Callable

import simpy

from trafficmas.contracts import BROADCAST_VEHICLES, Message

LOG_FIELDS = ("sent_at", "deliver_at", "sender", "receiver", "performative", "topic",
              "conversation", "lost", "payload")


class MessageBus:
    """Delivers `Message`s after a latency; each delivery can be lost independently.

    Receivers are agent ids, `zone:<k>` (every agent registered in zone k) or
    `vehicles` (every vehicle subscriber, a single radio broadcast). Every delivery
    attempt counts as one message, which is what the communication-cost metric uses.
    """

    def __init__(self, env: simpy.Environment, rng: random.Random, latency: float = 0.1,
                 jitter: float = 0.0, loss: float = 0.0,
                 log: bool = False, log_payload: bool = False, log_path: str | None = None) -> None:
        self.env = env
        self.rng = rng
        self.latency = latency
        self.jitter = jitter
        self.loss = loss
        self.agents: dict[str, object] = {}
        self.zones: dict[str, list[str]] = {}
        self.vehicle_subscribers: dict[str, Callable[[Message], None]] = {}
        self.sent = 0
        self.dropped = 0
        self.by_topic: Counter[str] = Counter()

        # For Message Log
        self.log_path = log_path
        self.log_enabled = log or log_path is not None
        self.log_payload = log_payload
        self.records: list[dict] = []

    def register(self, agent, zone: str | None = None) -> None:
        self.agents[agent.id] = agent
        if zone is not None:
            self.zones.setdefault(zone, []).append(agent.id)

    def subscribe_vehicle(self, vid: str, callback: Callable[[Message], None]) -> None:
        self.vehicle_subscribers[vid] = callback

    def send(self, msg: Message) -> None:
        msg.sent_at = self.env.now
        if msg.receiver == BROADCAST_VEHICLES:
            self._count(msg)
            targets = list(self.vehicle_subscribers.values())
            delay = self._schedule(msg, lambda m: [cb(m) for cb in targets])
            self._record(msg, BROADCAST_VEHICLES, self.env.now + delay)
            return
        if msg.receiver.startswith("zone:"):
            receivers = [a for a in self.zones.get(msg.receiver[5:], []) if a != msg.sender]
        else:
            receivers = [msg.receiver]
        for rid in receivers:
            agent = self.agents.get(rid)
            if agent is None:
                continue
            self._count(msg)
            # ramura de pierdere
            if self.loss > 0 and self.rng.random() < self.loss:
                self.dropped += 1
                self._record(msg, rid, None)
                continue
            delay = self._schedule(msg, agent.on_message)
            self._record(msg, rid, self.env.now + delay)

    def _count(self, msg: Message) -> None:
        self.sent += 1
        self.by_topic[msg.topic] += 1

    def _schedule(self, msg: Message, handler: Callable[[Message], object]) -> None:
        delay = self.latency
        if self.jitter > 0:
            delay += self.rng.uniform(0.0, self.jitter)
        ev = self.env.timeout(delay)
        ev.callbacks.append(lambda _ev: handler(msg))
        return delay


    def _record(self, msg: Message, receiver: str, deliver_at: float | None) -> None:
        if not self.log_enabled:
            return
        self.records.append({
            "sent_at": msg.sent_at, "deliver_at": deliver_at,
            "sender": msg.sender, "receiver": receiver,
            "performative": msg.performative, "topic": msg.topic,
            "conversation": msg.conversation, "lost": deliver_at is None,
            "payload": json.dumps(msg.payload, default=str) if self.log_payload else "",
        })

    def write_log(self) -> None:
        if self.log_path is None:
            return
        with open(self.log_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            w.writeheader()
            w.writerows(self.records)
