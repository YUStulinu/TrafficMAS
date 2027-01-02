"""Green waves: do vehicles find green when they reach the next junction?

Both classes read the simulation once per second, after the junctions have made their
decisions, and change nothing in it. They are opt-in (`green_waves: true` in an experiment
file, `python -m trafficmas waves` for the figure), so the other runs do not pay for them.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from trafficmas.network.road import Link
    from trafficmas.sim.engine import Simulation

PERIOD = 900.0   # s; the green share is taken per quarter of an hour, because it follows the demand
WAVE = 3         # junctions crossed in a row without a stop
STOP = 2.0       # s; a shorter wait is no stop: with green and nobody ahead, a single lane needs up to 2 s


class GreenWaveProbe:
    """Measures green waves over the demand period of one run, ambulances left out.

    * `green_arrivals`: share of the vehicles whose light is green when they reach the stop line.
      Lights change on whole seconds, so this is the light set at the last whole second. The next one
      would be too late: by then the junction has already reacted to the vehicle itself.
      Only links between two junctions with lights count: vehicles enter the network at random,
      so no wave can form before the first junction.
    * `platoon_ratio`: `green_arrivals` over the share expected if the lights ignored the
      traffic, which is the share of time each light is green (the platoon ratio of the Highway
      Capacity Manual). It is 1 for arrivals at random and above 1 when green meets the traffic.
    * `wave_share`: of the vehicles that cross at least WAVE junctions with lights, the share that
      crosses WAVE of them in a row without a stop.
    """

    def __init__(self, sim: Simulation) -> None:
        self.sim = sim
        self.signals = {nid: a for nid, a in sim.agents.items() if a.signalized}
        self.arrivals = 0
        self.on_green = 0
        self.expected = 0.0                      # arrivals on green if the lights ignored the traffic
        self.trips: dict[str, list] = {}         # vehicle -> [junctions, in a row, longest row, wait so far]
        self._due: dict[int, list] = defaultdict(list)   # second -> (junction, phase) of the vehicles due then
        self._reached: Counter = Counter()       # (junction, phase) -> vehicles, in the current period
        self._green: Counter = Counter()         # (junction, phase) -> seconds of green, in the current period
        self._seconds = 0
        sim.env.process(self._watch(sim.env))

    def _watch(self, env):
        last = -1.0
        while env.now <= self.sim.duration:
            self._look_at_the_lights(int(env.now))
            for link in self.sim.net.links.values():
                for v in reversed(link.travellers.values()):   # the newest are at the end
                    if v.entered_at <= last:
                        break
                    if not v.is_emergency:
                        self._entered(v, link)
            if self._seconds >= PERIOD:
                self._close_period()
            last = env.now
            yield env.timeout(1.0)

    def _look_at_the_lights(self, second: int) -> None:
        self._seconds += 1
        for nid, agent in self.signals.items():
            if not agent.in_intergreen:
                self._green[nid, agent.phase] += 1
        for nid, phase in self._due.pop(second, ()):
            self._arrives(nid, phase)

    def _arrives(self, nid: str, phase: int) -> None:
        agent = self.signals[nid]
        self._reached[nid, phase] += 1
        self.arrivals += 1
        self.on_green += agent.phase == phase and not agent.in_intergreen

    def _entered(self, v, link: Link) -> None:
        trip = self.trips.setdefault(v.id, [0, 0, 0, v.wait])   # a wait at the gateway is not a red light
        lights_behind = v.idx > 0 and link.u in self.signals
        if v.wait - trip[3] >= STOP:
            trip[1] = 0
        elif lights_behind:
            trip[1] += 1
            trip[2] = max(trip[2], trip[1])
        trip[0] += lights_behind
        trip[3] = v.wait
        if lights_behind and link.v in self.signals and link.v != v.dest:
            phase = self.signals[link.v].node.phase_of[link.id, v.route[v.idx + 1].id]
            second = int(v.stopline_at)
            if second > self.sim.env.now:
                self._due[second].append((link.v, phase))
            else:   # a link shorter than one second: the lights of this second have been read already
                self._arrives(link.v, phase)

    def _close_period(self) -> None:
        self.expected += sum(n * self._green[key] for key, n in self._reached.items()) / max(1, self._seconds)
        self._reached.clear()
        self._green.clear()
        self._seconds = 0

    def summary(self) -> dict:
        self._close_period()
        rows = [longest for junctions, _, longest, _ in self.trips.values() if junctions >= WAVE]
        nan = float("nan")
        return {"green_arrivals": self.on_green / self.arrivals if self.arrivals else nan,
                "platoon_ratio": self.on_green / self.expected if self.expected else nan,
                "wave_share": sum(n >= WAVE for n in rows) / len(rows) if rows else nan}


class CorridorTrace:
    """Every vehicle on a chain of links, second by second, for a time-space diagram.

    `legs`: vehicle id -> {link index: [entered at, reached the stop line at, left at]}, where
    `left at` stays None for a vehicle that was still there at the end.
    `green`: for the junction at the end of every link but the last, the [from, to] intervals in
    which the light towards the next link of the chain is green.
    """

    def __init__(self, sim: Simulation, links: list[Link]) -> None:
        self.sim = sim
        self.links = links
        self.legs: dict[str, dict[int, list]] = {}
        self.green: list[list[list[float]]] = [[] for _ in links[:-1]]
        self._here: list[set[str]] = [set() for _ in links]
        sim.env.process(self._watch(sim.env))

    def _watch(self, env):
        lights = [(self.sim.agents[a.v], (a.id, b.id))
                  for a, b in zip(self.links, self.links[1:], strict=False)]
        while True:
            now = env.now
            for intervals, (agent, movement) in zip(self.green, lights, strict=True):
                if not agent.in_intergreen and agent.node.phase_of.get(movement) == agent.phase:
                    if intervals and intervals[-1][1] == now:
                        intervals[-1][1] = now + 1.0
                    else:
                        intervals.append([now, now + 1.0])
            for i, link in enumerate(self.links):
                here = {v.id: v for v in link.travellers.values()}
                here.update((v.id, v) for q in link.queues.values() for v in q)
                for vid in self._here[i] - here.keys():   # it crossed the junction in this very second
                    self.legs[vid][i][2] = now
                for vid in here.keys() - self._here[i]:
                    v = here[vid]
                    self.legs.setdefault(vid, {})[i] = [v.entered_at, v.stopline_at, None]
                self._here[i] = set(here)
            yield env.timeout(1.0)
