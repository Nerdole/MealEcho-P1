"""
Nexus — deterministic finite machine with inputs (Phase 2 core).

    M = (X, U, T, O)      T : X x U -> X      O : X -> Y   (output depends on the state)

Strictly speaking this is a Moore machine (the output is attached to the state); the name
NexusMealyMachine follows the project note. A Mealy output O(x, u) can be modelled by adding the
last input to the state.

Predictive equivalence (project note, extended to inputs):
    x ~_1 y        iff  O(x) = O(y)
    x ~_{j+1} y    iff  O(x) = O(y)  and  for every u in U:  T(x,u) ~_j T(y,u)
    m* = min { j >= 1 : |P_{j+1}| = |P_j| },     Q = |P_{m*}|

Facts implemented and tested here (see the note, section 7):
  * P_{j+1} refines P_j, so P_{j+1} = P_j  iff  |P_{j+1}| = |P_j|   (no quadratic comparison needed).
  * Moore bound: m* <= |X|.
  * The stable partition is a congruence; the quotient reproduces every output sequence for every
    input word; it is the coarsest such congruence and is itself reduced.
  * Two inequivalent states are separated by an input word of length <= m* - 1.
"""
from __future__ import annotations

from itertools import product
from typing import Callable, Dict, Hashable, Iterable, List, Optional, Sequence, Tuple, Union

State = Hashable
Input = Hashable
Output = Hashable
Partition = Dict[State, int]


class NexusMealyMachine:
    def __init__(self, states: Iterable[State], inputs: Iterable[Input],
                 transition: Union[Dict[Tuple[State, Input], State], Callable[[State, Input], State]],
                 output: Union[Dict[State, Output], Callable[[State], Output]]):
        self.states: List[State] = list(states)
        self.inputs: List[Input] = list(inputs)
        if len(set(self.states)) != len(self.states):
            raise ValueError("duplicate states")
        if len(set(self.inputs)) != len(self.inputs):
            raise ValueError("duplicate inputs")
        if not self.states or not self.inputs:
            raise ValueError("a machine needs at least one state and one input")
        known = set(self.states)
        self._delta: Dict[Tuple[State, Input], State] = {}
        for x in self.states:
            for u in self.inputs:
                y = transition[(x, u)] if isinstance(transition, dict) else transition(x, u)
                if y not in known:
                    raise ValueError(f"transition ({x!r}, {u!r}) leaves the state space: {y!r}")
                self._delta[(x, u)] = y
        self._out: Dict[State, Output] = {
            x: (output[x] if isinstance(output, dict) else output(x)) for x in self.states
        }
        self._cache: Optional[Tuple[List[Partition], int]] = None

    # ------------------------------------------------------------------ constructors
    @classmethod
    def autonomous(cls, states: Iterable[State], step: Callable[[State], State],
                   observe: Callable[[State], Output]) -> "NexusMealyMachine":
        """Phase 1 systems (X, T, O) are the machines with a single input."""
        return cls(states, ["step"], lambda x, u: step(x), observe)

    # ------------------------------------------------------------------ basic semantics
    def delta(self, x: State, u: Input) -> State:
        return self._delta[(x, u)]

    def out(self, x: State) -> Output:
        return self._out[x]

    def run(self, x: State, word: Sequence[Input]) -> Tuple[Output, ...]:
        """Outputs along the path: O(x0), O(x1), ..., O(x_len)."""
        res = [self._out[x]]
        for u in word:
            x = self._delta[(x, u)]
            res.append(self._out[x])
        return tuple(res)

    def reachable(self, initial: Iterable[State]) -> set:
        seen, stack = set(initial), list(initial)
        while stack:
            x = stack.pop()
            for u in self.inputs:
                y = self._delta[(x, u)]
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        return seen

    def restrict(self, initial: Iterable[State]) -> "NexusMealyMachine":
        """Sub-machine on the states reachable from `initial` (Q depends on the admissible starts)."""
        keep = self.reachable(initial)
        states = [x for x in self.states if x in keep]
        return NexusMealyMachine(states, self.inputs, lambda x, u: self._delta[(x, u)], lambda x: self._out[x])

    # ------------------------------------------------------------------ predictive partitions
    def _canonical(self, signatures: Dict[State, Hashable]) -> Partition:
        ids: Dict[Hashable, int] = {}
        part: Partition = {}
        for x in self.states:                       # order of self.states => deterministic ids
            part[x] = ids.setdefault(signatures[x], len(ids))
        return part

    @staticmethod
    def class_count(p: Partition) -> int:
        return len(set(p.values()))

    def partitions(self) -> Tuple[List[Partition], int]:
        """Returns ([P_1, ..., P_{m*+1}], m*)."""
        if self._cache is not None:
            return self._cache
        parts = [self._canonical({x: self._out[x] for x in self.states})]
        while True:
            prev = parts[-1]
            new = self._canonical({
                x: (self._out[x], tuple(prev[self._delta[(x, u)]] for u in self.inputs))
                for x in self.states
            })
            # (out, successors' classes) refines prev by construction; check on the pair relation
            assert len({(prev[x], new[x]) for x in self.states}) == self.class_count(new), "refinement violated"
            parts.append(new)
            if self.class_count(new) == self.class_count(prev):
                m_star = len(parts) - 1
                break
            if len(parts) > len(self.states) + 2:
                raise RuntimeError("no stabilization within the Moore bound: bug")
        assert m_star <= len(self.states), "Moore bound violated"
        self._cache = (parts, m_star)
        return self._cache

    @property
    def m_star(self) -> int:
        return self.partitions()[1]

    @property
    def Q(self) -> int:
        return self.class_count(self.partitions()[0][-1])

    def stable_partition(self) -> Partition:
        return self.partitions()[0][-1]

    # ------------------------------------------------------------------ quotient
    def is_congruence(self, p: Partition) -> bool:
        """Same class => same output and, for every input, successors in the same class."""
        rep: Dict[int, State] = {}
        for x in self.states:
            c = p[x]
            if c not in rep:
                rep[c] = x
                continue
            r = rep[c]
            if self._out[x] != self._out[r]:
                return False
            if any(p[self._delta[(x, u)]] != p[self._delta[(r, u)]] for u in self.inputs):
                return False
        return True

    def quotient(self) -> Tuple["NexusMealyMachine", Partition]:
        p = self.stable_partition()
        if not self.is_congruence(p):
            raise RuntimeError("stable partition is not a congruence: bug")
        rep: Dict[int, State] = {}
        for x in self.states:
            rep.setdefault(p[x], x)
        classes = sorted(rep)
        q = NexusMealyMachine(
            classes, self.inputs,
            lambda c, u: p[self._delta[(rep[c], u)]],
            lambda c: self._out[rep[c]],
        )
        return q, p

    def verify_quotient(self, max_word_length: Optional[int] = None) -> Dict[str, object]:
        """Proof obligations of the quotient theorem + an independent exhaustive output comparison."""
        q, pi = self.quotient()
        compat = all(
            pi[self._delta[(x, u)]] == q.delta(pi[x], u) for x in self.states for u in self.inputs
        ) and all(self._out[x] == q.out(pi[x]) for x in self.states)
        n = len(self.states)
        L = n if max_word_length is None else max_word_length
        outputs_equal = all(
            self.run(x, w) == q.run(pi[x], w)
            for x in self.states
            for k in range(L + 1)
            for w in product(self.inputs, repeat=k)
        )
        return {"projection_compatible": compat, "outputs_equal_up_to_length": (L, outputs_equal),
                "quotient_is_reduced": q.Q == len(q.states), "Q": self.Q, "|X|": n}

    # ------------------------------------------------------------------ separating words
    def distinguishing_word(self, x: State, y: State) -> Optional[Tuple[Input, ...]]:
        """None if x and y are equivalent; else a shortest-level word whose output sequences differ."""
        parts, _ = self.partitions()
        if parts[-1][x] == parts[-1][y]:
            return None

        def first_level(a: State, b: State) -> int:
            return next(j for j, p in enumerate(parts, start=1) if p[a] != p[b])

        word: List[Input] = []
        while True:
            j = first_level(x, y)
            if j == 1:
                return tuple(word)
            prev = parts[j - 2]                    # P_{j-1}: x and y still equal here
            u = next(u for u in self.inputs if prev[self._delta[(x, u)]] != prev[self._delta[(y, u)]])
            word.append(u)
            x, y = self._delta[(x, u)], self._delta[(y, u)]
