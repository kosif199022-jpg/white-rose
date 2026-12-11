"""Re-implementations (in our own words) of the core ideas taught in
Poole & Mackworth, "Python Code for Artificial Intelligence:
Foundations of Computational Agents", v0.8.3 (2020).
All code here is written from scratch for this lesson; the book's own code
is CC BY-NC-SA 4.0 and is NOT copied. Run: python3 poole_mackworth_ai.py
"""
import heapq, math, random
from collections import defaultdict

# ---------------------------------------------------------------- 1. SEARCH
# A search problem = start node, neighbours (arcs with costs), goal test,
# optional heuristic. One generic searcher, many strategies via the frontier.

class Path:
    """An immutable path: a list of nodes plus its cost. Extending a path
    builds a NEW path (no side effects on the old one)."""
    def __init__(self, nodes, cost=0.0):
        self.nodes, self.cost = list(nodes), cost
    def end(self):
        return self.nodes[-1]
    def extend(self, node, step_cost):
        return Path(self.nodes + [node], self.cost + step_cost)
    def __repr__(self):
        return " -> ".join(map(str, self.nodes)) + f"  (cost {self.cost})"

class GraphProblem:
    def __init__(self, start, goal, arcs, heuristic=None):
        # arcs: {node: [(neighbour, cost), ...]}
        self.start, self.goal = start, goal
        self.arcs, self.h = arcs, heuristic or (lambda n: 0)
    def is_goal(self, n):
        return n == self.goal
    def neighbours(self, n):
        return self.arcs.get(n, [])

def generic_search(problem, frontier_kind="astar", prune=True):
    """frontier_kind: 'dfs' (stack), 'bfs' (queue), 'astar' (f = g + h),
    'lowest_cost' (f = g). prune=True keeps only the first (cheapest, since
    A* pops in f order) visit to each node -- multiple-path pruning."""
    if frontier_kind == "dfs":
        frontier, pop, push = [], lambda: frontier.pop(), lambda p, v: frontier.append(p)
    elif frontier_kind == "bfs":
        from collections import deque
        frontier = deque()
        pop, push = lambda: frontier.popleft(), lambda p, v: frontier.append(p)
    else:  # priority-queue frontiers
        frontier, counter = [], [0]
        def push(p, v):
            counter[0] += 1
            heapq.heappush(frontier, (v, counter[0], p))
        def pop():
            return heapq.heappop(frontier)[2]
    start = Path([problem.start])
    push(start, 0)
    expanded, seen = 0, set()
    while frontier:
        path = pop()
        if prune and path.end() in seen:
            continue
        seen.add(path.end())
        expanded += 1
        if problem.is_goal(path.end()):
            return path, expanded
        for nxt, c in problem.neighbours(path.end()):
            new = path.extend(nxt, c)
            if frontier_kind == "astar":
                val = new.cost + problem.h(nxt)
            elif frontier_kind == "lowest_cost":
                val = new.cost
            else:
                val = 0
            push(new, val)
    return None, expanded

# Delivery graph from the book's running example (nodes are rooms/offices).
DELIVERY = {
    "a": [("b", 1), ("c", 4)], "b": [("a", 1), ("c", 2), ("d", 5)],
    "c": [("a", 4), ("b", 2), ("d", 1), ("g", 3)],
    "d": [("b", 5), ("c", 1), ("g", 2)], "g": [],
}
HEUR = {"a": 5, "b": 4, "c": 2, "d": 1, "g": 0}  # admissible: never overestimates

def demo_search():
    print("== 1. SEARCH ==")
    for kind in ("dfs", "bfs", "lowest_cost", "astar"):
        p, n = generic_search(GraphProblem("a", "g", DELIVERY, lambda x: HEUR[x]), kind)
        print(f"{kind:12s} {p}   expanded={n}")
    # A* must find an optimal path of cost 6 (a-b-c-g and a-b-c-d-g both cost 6);
    # DFS finds a longer one (cost 7).
    p, _ = generic_search(GraphProblem("a", "g", DELIVERY, lambda x: HEUR[x]), "astar")
    assert p.cost == 6 and p.end() == "g"

# ---------------------------------------------------------------- 2. CSP
# A CSP = variables with domains + constraints (functions on assignments).
# Solve with backtracking search + arc consistency (generalised AC-3 style).

class CSP:
    def __init__(self, domains, constraints):
        self.domains = {v: set(d) for v, d in domains.items()}
        self.constraints = constraints  # list of (scope, predicate)

    def consistent(self, assignment):
        return all(pred(assignment) for scope, pred in self.constraints
                   if all(v in assignment for v in scope))

def arc_consistent(csp, domains):
    """Prune every value that has no supporting assignment in some constraint.
    Returns reduced domains (or None if some domain empties)."""
    domains = {v: set(d) for v, d in domains.items()}
    changed = True
    while changed:
        changed = False
        for scope, pred in csp.constraints:
            for var in scope:
                others = [v for v in scope if v != var]
                keep = set()
                for val in domains[var]:
                    # is there an assignment to the others making pred true?
                    def supports(assign, i=0):
                        if i == len(others):
                            return pred({**assign, var: val})
                        v = others[i]
                        return any(supports({**assign, v: x}, i + 1)
                                   for x in domains[v])
                    if supports({}):
                        keep.add(val)
                if keep != domains[var]:
                    domains[var] = keep
                    changed = True
                    if not keep:
                        return None
    return domains

def backtrack(csp, domains=None, assignment=None):
    domains = arc_consistent(csp, domains or csp.domains)
    if domains is None:
        return None
    assignment = dict(assignment or {})
    if len(assignment) == len(csp.domains):
        return assignment
    # most-constrained-variable first: smallest remaining domain
    var = min((v for v in csp.domains if v not in assignment),
              key=lambda v: len(domains[v]))
    for val in sorted(domains[var], key=str):
        trial = {**assignment, var: val}
        if csp.consistent(trial):
            sol = backtrack(csp, {**domains, var: {val}}, trial)
            if sol is not None:
                return sol
    return None

def demo_csp():
    print("\n== 2. CSP (map colouring: WA,NT,SA,Q,NSW,V,T) ==")
    neighbours = {"WA": ["NT", "SA"], "NT": ["WA", "SA", "Q"], "SA": ["WA", "NT", "Q", "NSW", "V"],
                  "Q": ["NT", "SA", "NSW"], "NSW": ["Q", "SA", "V"], "V": ["SA", "NSW"], "T": []}
    colours = {"red", "green", "blue"}
    cons = [( (a, b), (lambda a, b: (lambda asg: asg[a] != asg[b]))(a, b) )
            for a in neighbours for b in neighbours[a] if a < b]
    csp = CSP({v: colours for v in neighbours}, cons)
    sol = backtrack(csp)
    print("solution:", sol)
    assert sol and all(sol[a] != sol[b] for a in neighbours for b in neighbours[a])
    # arc consistency alone shrinks nothing here (3 colours, binary !=), but
    # with a unary constraint it does:
    csp2 = CSP({"A": {1, 2, 3}, "B": {1, 2, 3}},
               [(("A",), lambda a: a["A"] > 1), (("A", "B"), lambda a: a["A"] != a["B"])])
    print("AC-reduced domains:", arc_consistent(csp2, csp2.domains))
    assert arc_consistent(csp2, csp2.domains) == {"A": {2, 3}, "B": {1, 2, 3}}

# ---------------------------------------------------------------- 3. PLANNING (STRIPS)
# An action = preconditions + effects (feature:value dicts). A state is a
# feature:value dict; the goal is a partial state. Forward planning = search
# over states; regression = search backwards from the goal.

class Strips:
    def __init__(self, pre, eff, cost=1):
        self.pre, self.eff, self.cost = pre, eff, cost
    def applicable(self, state):
        return all(state.get(k) == v for k, v in self.pre.items())
    def apply(self, state):
        return {**state, **self.eff}

# Robot delivery domain (book Fig. 6.1): RLoc, RHC (has coffee), SWC (Sam
# wants coffee), MW (mail waiting), RHM (has mail).
ACTIONS = {
    "mc_cs":  Strips({"RLoc": "cs"}, {"RLoc": "off"}),
    "mc_off": Strips({"RLoc": "off"}, {"RLoc": "lab"}),
    "mc_lab": Strips({"RLoc": "lab"}, {"RLoc": "mr"}),
    "mc_mr":  Strips({"RLoc": "mr"}, {"RLoc": "cs"}),
    "mcc_cs": Strips({"RLoc": "cs"}, {"RLoc": "mr"}),
    "mcc_mr": Strips({"RLoc": "mr"}, {"RLoc": "lab"}),
    "mcc_lab":Strips({"RLoc": "lab"}, {"RLoc": "off"}),
    "mcc_off":Strips({"RLoc": "off"}, {"RLoc": "cs"}),
    "puc":    Strips({"RLoc": "cs", "RHC": False}, {"RHC": True}),
    "dc":     Strips({"RLoc": "off", "RHC": True}, {"RHC": False, "SWC": False}),
    "pum":    Strips({"RLoc": "mr", "MW": True}, {"RHM": True, "MW": False}),
    "dm":     Strips({"RLoc": "off", "RHM": True}, {"RHM": False}),
}

def forward_plan(start, goal, actions=ACTIONS):
    """Breadth-first forward search over states; returns the action list."""
    def key(s):
        return tuple(sorted(s.items()))
    frontier = [(start, [])]
    seen = {key(start)}
    while frontier:
        state, plan = frontier.pop(0)
        if all(state.get(k) == v for k, v in goal.items()):
            return plan
        for name, act in actions.items():
            if act.applicable(state):
                ns = act.apply(state)
                if key(ns) not in seen:
                    seen.add(key(ns))
                    frontier.append((ns, plan + [name]))
    return None

def demo_planning():
    print("\n== 3. STRIPS PLANNING (deliver coffee) ==")
    start = {"RLoc": "lab", "MW": True, "SWC": True, "RHC": False, "RHM": False}
    plan = forward_plan(start, {"SWC": False})
    print("plan:", plan)
    assert plan is not None
    s = dict(start)
    for a in plan:
        s = ACTIONS[a].apply(s)
    assert s["SWC"] is False
    plan2 = forward_plan(start, {"SWC": False, "MW": False, "RHM": False})
    print("deliver coffee + mail:", plan2)
    assert plan2 is not None

# ---------------------------------------------------------------- 4. SUPERVISED LEARNING
# A learner takes a dataset and returns a predictor. Two tiny learners:
# a decision stump (best single threshold split, by error) and least-squares
# linear regression solved by gradient descent.

def decision_stump(data):
    """data: list of (x, y) with y in {0,1}. Returns (threshold, predict)."""
    xs = sorted({x for x, _ in data})
    best = (float("inf"), None)
    for t in [(a + b) / 2 for a, b in zip(xs, xs[1:])]:
        for flip in (False, True):
            def predict_one(x, t=t, flip=flip):
                v = 0 if x < t else 1
                return 1 - v if flip else v
            err = sum(1 for x, y in data if predict_one(x) != y)
            if err < best[0]:
                best = (err, (t, flip))
    (t, flip), err = best[1], best[0]
    return (lambda x: (0 if (x < t) else 1) if not flip else (1 if (x < t) else 0)), err

def linear_regression(data, lr=0.002, steps=20000):
    """y ~= w*x + b, fitted by gradient descent on squared error."""
    w, b = 0.0, 0.0
    n = len(data)
    for _ in range(steps):
        gw = sum(-2 * x * (y - (w * x + b)) for x, y in data) / n
        gb = sum(-2 * (y - (w * x + b)) for x, y in data) / n
        w, b = w - lr * gw, b - lr * gb
    return w, b

def demo_learning():
    print("\n== 4. SUPERVISED LEARNING ==")
    data = [(1, 0), (2, 0), (3, 0), (6, 1), (7, 1), (8, 1)]
    pred, err = decision_stump(data)
    print("stump errors:", err, "predict(2) =", pred(2), "predict(7) =", pred(7))
    assert err == 0 and pred(2) == 0 and pred(7) == 1
    pts = [(x, 2 * x + 7) for x in range(10)]
    w, b = linear_regression(pts)
    print(f"linear fit: y = {w:.3f}*x + {b:.3f}  (true: 2x+7)")
    assert abs(w - 2) < 0.05 and abs(b - 7) < 0.2
    # cross-validation: hold out every 3rd point, average the error
    errs = []
    for fold in range(3):
        train = [p for i, p in enumerate(pts) if i % 3 != fold]
        test = [p for i, p in enumerate(pts) if i % 3 == fold]
        w, b = linear_regression(train, steps=20000)
        errs.append(sum((y - (w * x + b)) ** 2 for x, y in test) / len(test))
    print("3-fold CV mean squared error:", round(sum(errs) / 3, 4))
    assert sum(errs) / 3 < 0.1

# ---------------------------------------------------------------- 5. MDP VALUE ITERATION
# An MDP = states, actions, transition probabilities, rewards, discount.
# Value iteration: V <- max_a sum_s' P(s'|s,a) [R + gamma V(s')].

def value_iteration(states, actions, trans, reward, gamma=0.9, tol=1e-6):
    """trans[(s,a)] = [(s2, prob)], reward[(s,a,s2)] = r. Returns (V, policy)."""
    V = {s: 0.0 for s in states}
    while True:
        delta = 0.0
        for s in states:
            best = max(
                sum(p * (reward.get((s, a, s2), 0) + gamma * V[s2])
                    for s2, p in trans[(s, a)])
                for a in actions)
            delta = max(delta, abs(best - V[s]))
            V[s] = best
        if delta < tol:
            break
    policy = {}
    for s in states:
        policy[s] = max(actions, key=lambda a: sum(
            p * (reward.get((s, a, s2), 0) + gamma * V[s2])
            for s2, p in trans[(s, a)]))
    return V, policy

def demo_mdp():
    print("\n== 5. MDP VALUE ITERATION (2-state toy) ==")
    states, actions = ["healthy", "sick"], ["rest", "work"]
    trans = {("healthy", "rest"): [("healthy", 0.9), ("sick", 0.1)],
             ("healthy", "work"): [("healthy", 0.6), ("sick", 0.4)],
             ("sick", "rest"): [("healthy", 0.7), ("sick", 0.3)],
             ("sick", "work"): [("healthy", 0.2), ("sick", 0.8)]}
    reward = {("healthy", "rest", "healthy"): 1, ("healthy", "work", "healthy"): 3,
              ("sick", "rest", "healthy"): 1, ("sick", "work", "healthy"): 3,
              ("healthy", "work", "sick"): -2, ("sick", "work", "sick"): -2}
    V, pol = value_iteration(states, actions, trans, reward, gamma=0.8)
    print("V:", {k: round(v, 2) for k, v in V.items()}, "policy:", pol)
    assert pol["sick"] == "rest" and pol["healthy"] == "work"

# ---------------------------------------------------------------- 6. Q-LEARNING
# Model-free RL: Q(s,a) <- (1-alpha) Q(s,a) + alpha [r + gamma max_a' Q(s',a')].
# Epsilon-greedy exploration; alpha may shrink with visits (1/k).

class GridWorld:
    """4x3 grid, goal (3,2) = +10, pit (3,1) = -10, walls at (1,1)."""
    def __init__(self, seed=0):
        self.rng = random.Random(seed)
        self.state = (0, 0)
    def actions(self, s):
        return ["up", "down", "left", "right"]
    def step(self, a):
        x, y = self.state
        dx, dy = {"up": (0, 1), "down": (0, -1), "left": (-1, 0), "right": (1, 0)}[a]
        nx, ny = x + dx, y + dy
        if 0 <= nx <= 3 and 0 <= ny <= 2 and (nx, ny) != (1, 1):
            self.state = (nx, ny)
        if self.state == (3, 2):
            return self.state, 10, True
        if self.state == (3, 1):
            return self.state, -10, True
        return self.state, -1, False
    def reset(self):
        self.state = (0, 0)
        return self.state

def q_learn(env, episodes=3000, gamma=0.9, explore=0.1, seed=0):
    rng = random.Random(seed)
    Q, visits = defaultdict(float), defaultdict(int)
    for _ in range(episodes):
        s = env.reset()
        done = False
        while not done:
            if rng.random() < explore:
                a = rng.choice(env.actions(s))
            else:
                a = max(env.actions(s), key=lambda act: Q[(s, act)])
            s2, r, done = env.step(a)
            visits[(s, a)] += 1
            alpha = 1.0 / visits[(s, a)]
            best_next = 0 if done else max(Q[(s2, act)] for act in env.actions(s2))
            Q[(s, a)] += alpha * (r + gamma * best_next - Q[(s, a)])
            s = s2
    return Q

def demo_qlearning():
    print("\n== 6. Q-LEARNING (gridworld) ==")
    Q = q_learn(GridWorld(), episodes=3000, seed=1)
    policy = {}
    env = GridWorld()
    for x in range(4):
        for y in range(3):
            s = (x, y)
            if s in ((1, 1), (3, 2), (3, 1)):
                continue
            policy[s] = max(env.actions(s), key=lambda a: Q[(s, a)])
    print("greedy policy:", policy)
    # From the start (0,0) the greedy walk must reach the goal, never the pit.
    env.reset()
    s, path = (0, 0), [(0, 0)]
    for _ in range(20):
        s, _, done = env.step(policy[s])
        path.append(s)
        if done:
            break
    print("greedy walk from (0,0):", path)
    assert s == (3, 2), f"ended at {s}"

# ---------------------------------------------------------------- 7. MDP (BOOK EXAMPLE)
# The book's partying MDP (healthy2, Ch. 9): states Healthy/Sick, actions
# Relax/Party, discount 0.8. Rewards: Relax 7 healthy / 0 sick, Party 10 / 2.

def demo_mdp_book():
    print("\n== 7. MDP VALUE ITERATION (book: healthy/sick, party/relax) ==")
    states = ["Healthy", "Sick"]
    actions = ["Relax", "Party"]
    # trans[s][a] = (P(Healthy), P(Sick)); reward[s][a] = expected reward
    trans2 = (((0.95, 0.05), (0.7, 0.3)), ((0.5, 0.5), (0.1, 0.9)))
    reward2 = ((7, 10), (0, 2))
    trans, reward = {}, {}
    for si, s in enumerate(states):
        for ai, a in enumerate(actions):
            trans[(s, a)] = [(states[0], trans2[si][ai][0]),
                             (states[1], trans2[si][ai][1])]
            for s2 in states:
                reward[(s, a, s2)] = reward2[si][ai]
    V, pol = value_iteration(states, actions, trans, reward, gamma=0.8)
    print("V:", {k: round(v, 2) for k, v in V.items()}, "policy:", pol)
    assert abs(V["Healthy"] - 35.71) < 0.05 and abs(V["Sick"] - 23.81) < 0.05
    assert pol == {"Healthy": "Party", "Sick": "Relax"}

# ---------------------------------------------------------------- 8. VARIABLE ELIMINATION
# The book's chain belief network bn1 (Ch. 8): A -> B -> C with the book's
# tables. Query P(C) by eliminating A, then B, then normalising.

def demo_ve():
    print("\n== 8. VARIABLE ELIMINATION (chain A -> B -> C) ==")
    fa = {(False,): 0.4, (True,): 0.6}                       # P(A)
    fb = {(False, False): 0.9, (False, True): 0.1,           # P(B|A)
          (True, False): 0.2, (True, True): 0.8}
    fc = {(False, False): 0.5, (False, True): 0.5,           # P(C|B)
          (True, False): 0.3, (True, True): 0.7}
    g = {(b,): sum(fa[(a,)] * fb[(a, b)] for a in (False, True))
         for b in (False, True)}                             # eliminate A
    h = {(c,): sum(g[(b,)] * fc[(b, c)] for b in (False, True))
         for c in (False, True)}                             # eliminate B
    tot = sum(h.values())
    print("P(B=True) =", round(g[(True,)], 3),
          " P(C=True) =", round(h[(True,)] / tot, 3))
    assert abs(g[(True,)] - 0.52) < 1e-9 and abs(h[(True,)] / tot - 0.604) < 1e-9

# ---------------------------------------------------------------- 9. K-MEANS
# The book's learner (Ch. 10): keep class counts + feature sums only; assign
# each example to its nearest class mean, recompute, stop when stable.

def demo_kmeans():
    print("\n== 9. K-MEANS (two clusters) ==")
    rng = random.Random(7)
    data = [(rng.gauss(0, 0.4), rng.gauss(0, 0.4)) for _ in range(12)] + \
           [(rng.gauss(5, 0.4), rng.gauss(5, 0.4)) for _ in range(12)]
    feats = [lambda e: e[0], lambda e: e[1]]
    K = 2
    cc = [0] * K
    fs = [[0.0] * K for _ in feats]
    for eg in data:
        cl = rng.randrange(K)
        cc[cl] += 1
        for i, f in enumerate(feats):
            fs[i][cl] += f(eg)
    def mean(i, cl):
        return fs[i][cl] / cc[cl] if cc[cl] else 0.0
    def dist(cl, eg):
        return sum((mean(i, cl) - f(eg)) ** 2 for i, f in enumerate(feats))
    stable, it = False, 0
    while not stable and it < 100:
        it += 1
        ncc = [0] * K
        nfs = [[0.0] * K for _ in feats]
        for eg in data:
            cl = min(range(K), key=lambda c: dist(c, eg))
            ncc[cl] += 1
            for i, f in enumerate(feats):
                nfs[i][cl] += f(eg)
        stable = (ncc == cc and nfs == fs)
        cc, fs = ncc, nfs
    centers = sorted((mean(0, c), mean(1, c)) for c in range(K))
    print(f"converged in {it} steps; centers:",
          [(round(x, 2), round(y, 2)) for x, y in centers])
    assert it <= 10
    assert abs(centers[0][0]) < 0.6 and abs(centers[1][0] - 5) < 0.6

# ---------------------------------------------------------------- 10. EM
# The book's EM learner (Ch. 10): soft counts weighted by P(class | tuple);
# E-step from current counts, M-step recomputes them; judge by logloss.

def demo_em():
    print("\n== 10. EM (soft counts, binary features) ==")
    rng = random.Random(3)
    tuples = []
    for _ in range(30):
        tuples.append((0, 0) if rng.random() < 0.8 else
                      (0, 1) if rng.random() < 0.5 else (1, 0))
    for _ in range(30):
        tuples.append((1, 1) if rng.random() < 0.8 else
                      (1, 0) if rng.random() < 0.5 else (0, 1))
    feats = [lambda t: t[0], lambda t: t[1]]
    ranges = [sorted({f(t) for t in tuples}) for f in feats]
    def em_step(cc_, fc_):
        ncc = [0.0] * 2
        nfc = [{v: [0.0] * 2 for v in r} for r in ranges]
        for t in tuples:
            if cc_:
                un = []
                for c in range(2):
                    prod = 1.0
                    for i, f in enumerate(feats):
                        prod *= fc_[i][f(t)][c]
                    un.append(prod / (cc_[c] ** (len(feats) - 1)) if cc_[c] > 0 else 0.0)
                s = sum(un)
                dist_ = [u / s for u in un] if s > 0 else [0.5, 0.5]
            else:
                r = [rng.random() for _ in range(2)]
                s = sum(r)
                dist_ = [v / s for v in r]
            for c in range(2):
                ncc[c] += dist_[c]
                for i, f in enumerate(feats):
                    nfc[i][f(t)][c] += dist_[c]
        return ncc, nfc
    def logloss(cc_, fc_):
        tot = 0.0
        for t in tuples:
            res = 0.0
            for c in range(2):
                prod = 1.0
                for i, f in enumerate(feats):
                    prod *= fc_[i][f(t)][c]
                res += prod / (cc_[c] ** (len(feats) - 1))
            tot += -math.log2(res / len(tuples)) if res > 0 else float("inf")
        return tot / len(tuples)
    cc_, fc_ = None, None
    first = None
    for i in range(15):
        cc_, fc_ = em_step(cc_, fc_)
        ll = logloss(cc_, fc_)
        if i == 0:
            first = ll
    print(f"logloss first step: {first:.3f}  after 15 steps: {ll:.3f}  "
          f"class counts: {[round(v, 1) for v in cc_]}")
    assert ll < first

# ---------------------------------------------------------------- 11. MINIMAX + ALPHA-BETA
# The book's game tree (Ch. 11, Fig. 11.5): 16 leaves, several valued 888.
# Plain minimax visits every leaf; alpha-beta skips the ones it can prove
# irrelevant -- the 888s never enter the trace.

class GameNode:
    def __init__(self, is_max, value, children=None):
        self.is_max, self.value = is_max, value
        self.children = children or []
    def is_leaf(self):
        return not self.children

def _leaf(v):
    return GameNode(True, v)

FIG_TREE = GameNode(True, None, [
    GameNode(False, None, [
        GameNode(True, None, [GameNode(False, None, [_leaf(7), _leaf(9)]),
                              GameNode(False, None, [_leaf(6), _leaf(888)])]),
        GameNode(True, None, [GameNode(False, None, [_leaf(11), _leaf(12)]),
                              GameNode(False, None, [_leaf(888), _leaf(888)])])]),
    GameNode(False, None, [
        GameNode(True, None, [GameNode(False, None, [_leaf(5), _leaf(888)]),
                              GameNode(False, None, [_leaf(4), _leaf(888)])]),
        GameNode(True, None, [GameNode(False, None, [_leaf(888), _leaf(888)]),
                              GameNode(False, None, [_leaf(888), _leaf(888)])])])])

def demo_minimax():
    print("\n== 11. MINIMAX + ALPHA-BETA (book tree, 16 leaves) ==")
    def minimax(nd, cnt):
        if nd.is_leaf():
            cnt[0] += 1
            return nd.value
        vals = [minimax(c, cnt) for c in nd.children]
        return max(vals) if nd.is_max else min(vals)
    def alpha_beta(nd, alpha, beta, cnt):
        if nd.is_leaf():
            cnt[0] += 1
            return nd.value
        if nd.is_max:
            for c in nd.children:
                s = alpha_beta(c, alpha, beta, cnt)
                if s >= beta:
                    return s
                alpha = max(alpha, s)
            return alpha
        for c in nd.children:
            s = alpha_beta(c, alpha, beta, cnt)
            if s <= alpha:
                return s
            beta = min(beta, s)
        return beta
    c1, c2 = [0], [0]
    v1 = minimax(FIG_TREE, c1)
    v2 = alpha_beta(FIG_TREE, float("-inf"), float("inf"), c2)
    print(f"minimax value: {v1} (leaves visited: {c1[0]})   "
          f"alpha-beta value: {v2} (leaves visited: {c2[0]})")
    assert v1 == v2 == 7 and c1[0] == 16 and c2[0] < c1[0]

# ---------------------------------------------------------------- 12. COLLABORATIVE FILTERING
# The book's latent-factor learner (Ch. 13): prediction = global mean +
# user bias + item bias + dot product of hidden properties; SGD on shuffled
# ratings. Unknown users/items fall back to the global mean.

def demo_cf():
    print("\n== 12. COLLABORATIVE FILTERING (tiny ratings) ==")
    ratings = [("u1", "i1", 5), ("u1", "i2", 3), ("u1", "i3", 4), ("u2", "i1", 4),
               ("u2", "i2", 2), ("u2", "i4", 5), ("u3", "i2", 4), ("u3", "i3", 5),
               ("u3", "i4", 3), ("u4", "i1", 2), ("u4", "i3", 3), ("u4", "i4", 4)]
    rng = random.Random(5)
    ave = sum(r for _, _, r in ratings) / len(ratings)
    ub = defaultdict(float)
    ib = defaultdict(float)
    up = {u: [rng.uniform(-0.02, 0.02) for _ in range(2)] for u, _, _ in ratings}
    ip = {i: [rng.uniform(-0.02, 0.02) for _ in range(2)] for _, i, _ in ratings}
    def pred(u, i):
        return ave + ub[u] + ib[i] + sum(up[u][p] * ip[i][p] for p in range(2))
    def mse():
        return sum((pred(u, i) - r) ** 2 for u, i, r in ratings) / len(ratings)
    m0 = mse()
    for _ in range(300):
        for u, i, r in ratings:
            e = pred(u, i) - r
            ub[u] -= 0.02 * e
            ib[i] -= 0.02 * e
            for p in range(2):
                up[u][p] -= 0.02 * e * ip[i][p]
                ip[i][p] -= 0.02 * e * up[u][p]
    print(f"MSE before: {m0:.3f}  after 300 passes: {mse():.3f}  "
          f"cold-start prediction (new user/item): {ave:.2f}")
    assert mse() < m0 and mse() < 0.1

# ---------------------------------------------------------------- 13. HMM EXACT FILTER
# The book's animal-in-a-triangle HMM (Ch. 8): 4 states (middle + 3 corners),
# 3 microphones; close mic 0.6, far mic 0.1, middle 0.4. Filter = advance
# (transition) then observe (multiply by likelihood, normalise).

def demo_hmm():
    print("\n== 13. HMM EXACT FILTER (animal in triangle) ==")
    states_h = ["middle", "c1", "c2", "c3"]
    pobs = {"m1": {"middle": 0.4, "c1": 0.6, "c2": 0.1, "c3": 0.1},
            "m2": {"middle": 0.4, "c1": 0.1, "c2": 0.6, "c3": 0.1},
            "m3": {"middle": 0.4, "c1": 0.1, "c2": 0.1, "c3": 0.6}}
    trans_h = {"middle": {"middle": 0.7, "c1": 0.1, "c2": 0.1, "c3": 0.1},
               "c1": {"middle": 0.1, "c1": 0.8, "c2": 0.05, "c3": 0.05},
               "c2": {"middle": 0.1, "c1": 0.05, "c2": 0.8, "c3": 0.05},
               "c3": {"middle": 0.1, "c1": 0.05, "c2": 0.05, "c3": 0.8}}
    def observe(dist, obs):
        nd = {s: dist[s] * math.prod(pobs[m][s] if obs[m] else 1 - pobs[m][s]
                                     for m in obs) for s in states_h}
        t = sum(nd.values())
        return {s: v / t for s, v in nd.items()}
    def advance(dist):
        return {j: sum(trans_h[i][j] * dist[i] for i in states_h) for j in states_h}
    d1 = observe({s: 0.25 for s in states_h}, {"m1": 1, "m2": 0, "m3": 0})
    print("after obs (m1=1,m2=0,m3=0):",
          {k: round(v, 3) for k, v in d1.items()})
    assert abs(d1["c1"] - 0.692) < 0.005 and max(d1, key=d1.get) == "c1"
    d2 = observe(advance(d1), {"m1": 1, "m2": 0, "m3": 0})
    print("after advance + same obs again:",
          {k: round(v, 3) for k, v in d2.items()})
    assert abs(d2["c1"] - 0.878) < 0.005

if __name__ == "__main__":
    demo_search(); demo_csp(); demo_planning()
    demo_learning(); demo_mdp(); demo_qlearning()
    demo_mdp_book(); demo_ve(); demo_kmeans(); demo_em()
    demo_minimax(); demo_cf(); demo_hmm()
    print("\nALL DEMOS PASSED")
