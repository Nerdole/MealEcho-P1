#!/usr/bin/env python3
"""
Nexus Robot Prototype — Phase 1
A dependency-free finite-state simulation for a grid robot.

Model:
  X = (free cell, heading)
  O(x) = (front_blocked, left_blocked, right_blocked)
  T(x) = one deterministic policy step:
      - if the front is blocked, turn right in place
      - otherwise, move forward

This is a deterministic autonomous closed-loop policy model: the observation
chooses the next transition. It is not yet a general action-conditioned Nexus
compiler or a continuous LNN replacement.

The partition algorithm follows the note's recurrence:
  x ~_{j+1} y iff O(x)=O(y) and T(x) ~_j T(y)
P_1 groups states by their current observation. The first j with P_{j+1}=P_j
is reported as m* under the note's convention.
"""

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

# Headings: north, east, south, west
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))
HEADINGS = ("N", "E", "S", "W")
State = Tuple[int, int, int]  # x, y, heading index
Observation = Tuple[int, int, int]  # front, left, right blocked


@dataclass
class NexusGridRobot:
    width: int
    height: int
    walls: set

    def is_blocked(self, x: int, y: int) -> bool:
        return (
            x < 0 or y < 0 or x >= self.width or y >= self.height
            or (x, y) in self.walls
        )

    def states(self) -> List[State]:
        return [
            (x, y, h)
            for y in range(self.height)
            for x in range(self.width)
            if not self.is_blocked(x, y)
            for h in range(4)
        ]

    def observe(self, s: State) -> Observation:
        x, y, h = s
        dx, dy = DIRS[h]
        ldx, ldy = DIRS[(h - 1) % 4]
        rdx, rdy = DIRS[(h + 1) % 4]
        return (
            int(self.is_blocked(x + dx, y + dy)),
            int(self.is_blocked(x + ldx, y + ldy)),
            int(self.is_blocked(x + rdx, y + rdy)),
        )

    def step(self, s: State) -> State:
        x, y, h = s
        front_blocked, _, _ = self.observe(s)
        if front_blocked:
            return (x, y, (h + 1) % 4)  # turn right
        dx, dy = DIRS[h]
        return (x + dx, y + dy, h)  # move forward


def canonical_partition(signatures: Dict[State, object]) -> Dict[State, int]:
    """Map equal signatures to stable integer class IDs."""
    unique = {}
    result = {}
    for s in sorted(signatures):
        sig = signatures[s]
        if sig not in unique:
            unique[sig] = len(unique)
        result[s] = unique[sig]
    return result


def predictive_partitions(robot: NexusGridRobot):
    states = robot.states()
    # P_1: same immediate observation
    p = canonical_partition({s: robot.observe(s) for s in states})
    partitions = [p]
    # Build P_{j+1} from O(s) and class of T(s) in P_j.
    for _ in range(len(states) + 1):
        q = canonical_partition({
            s: (robot.observe(s), p[robot.step(s)])
            for s in states
        })
        partitions.append(q)
        if same_partition(p, q, states):
            return partitions, len(partitions) - 1
        p = q
    raise RuntimeError("Partition did not stabilize within finite-state bound")


def same_partition(a: Dict[State, int], b: Dict[State, int], states: Iterable[State]) -> bool:
    states = list(states)
    # Compare equivalence relations, not arbitrary class numbering.
    return all(
        (a[s] == a[t]) == (b[s] == b[t])
        for s in states for t in states
    )


def class_count(partition: Dict[State, int]) -> int:
    return len(set(partition.values()))


def future_observations(robot: NexusGridRobot, s: State, length: int):
    out = []
    for _ in range(length):
        out.append(robot.observe(s))
        s = robot.step(s)
    return tuple(out)


def verify_partition_refinement(robot: NexusGridRobot, partitions):
    states = robot.states()
    for j in range(len(partitions) - 1):
        old, new = partitions[j], partitions[j + 1]
        assert all(
            (new[s] == new[t]) <= (old[s] == old[t])
            for s in states for t in states
        ), f"Partition refinement failed between P_{j+1} and P_{j+2}"

    # Directly verify the recursive signature rule at every generated level.
    for idx in range(1, len(partitions)):
        prev, current = partitions[idx - 1], partitions[idx]
        expected = canonical_partition({
            s: (robot.observe(s), prev[robot.step(s)])
            for s in states
        })
        assert same_partition(current, expected, states), \
            f"Recurrence mismatch at P_{idx+1}"


def print_partition_summary(robot, partitions, m_star):
    states = robot.states()
    print("NEXUS ROBOT — FINITE-STATE VERIFICATION")
    print(f"Grid: {robot.width}x{robot.height}; free cells: "
          f"{len({(x, y) for x, y, _ in states})}; states |X|={len(states)}")
    print("Policy: if front blocked, turn right; otherwise move forward.")
    print("Observation: (front blocked, left blocked, right blocked).")
    print()
    for idx, p in enumerate(partitions, start=1):
        print(f"|P_{idx}| = {class_count(p)}")
    print(f"\nm* (first j >= 1 with P_(j+1) = P_j): {m_star}")
    print(f"Stable predictive classes Q: {class_count(partitions[-1])}")
    print("\nSample states and their first 8 observations:")
    for s in states[:8]:
        print(f"  state={s}, obs={robot.observe(s)}, "
              f"future={future_observations(robot, s, 8)}")


def main():
    # Small map with a central obstacle. Coordinates are zero-based.
    robot = NexusGridRobot(
        width=4,
        height=4,
        walls={(1, 1), (2, 1), (1, 2)}
    )
    partitions, m_star = predictive_partitions(robot)
    verify_partition_refinement(robot, partitions)

    # Core executable checks: finite state space, valid transitions, stable partition.
    states = robot.states()
    assert len(states) == 13 * 4
    assert all(robot.step(s) in set(states) for s in states)
    assert same_partition(partitions[-1], partitions[-2], states)
    assert m_star >= 1
    print_partition_summary(robot, partitions, m_star)
    print("\nPASS: all finite-state and partition-recursion checks succeeded.")


if __name__ == "__main__":
    main()
