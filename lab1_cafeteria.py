"""
BU-CSC 411 - Lab 1: The Central Cafeteria at peak
Matric No: 23/1581   CS Group A
AI declaration: I used an AI assistant minimally to help draft and explain this work.
                I have read, run and understood the code, and I can explain it.

ARENA RESULTS (paste YOUR Arena figures here after you run the model, 10 replications, 60 min):
    Experiment 1 Base : UMIS  Lq=____ Wq=____ util=____ | Serve Lq=____ Wq=____ util=____ | arrivals=____
    Experiment 2 Surge: UMIS  Lq=____ Wq=____ util=____ | Serve Lq=____ Wq=____ util=____ | arrivals=____
    Experiment 3 Own  : UMIS  Lq=____ Wq=____ util=____ | Serve Lq=____ Wq=____ util=____ | arrivals=____

NOTE: the function NAMES/SIGNATURES below are my own. Rename them to match the
      repository's test file exactly before you submit.
All returned decimals are rounded to 4 places.
"""
import math
import heapq
import random
import statistics

# ---------------------------------------------------------------- analytic checks
def utilisation(arrival_rate, mean_service, servers):
    """rho = lambda * E[S] / c"""
    return round(arrival_rate * mean_service / servers, 4)

def _erlang_c_raw(arrival_rate, mean_service, servers):
    a = arrival_rate * mean_service          # offered load
    rho = a / servers
    if rho >= 1:
        return 1.0                           # unstable: everybody waits
    s = sum(a**k / math.factorial(k) for k in range(servers))
    top = a**servers / (math.factorial(servers) * (1 - rho))
    return top / (s + top)

def erlang_c(arrival_rate, mean_service, servers):
    """Probability an arriving customer has to wait in an M/M/c queue (4 d.p.)."""
    return round(_erlang_c_raw(arrival_rate, mean_service, servers), 4)

def mmc_wait_in_queue(arrival_rate, mean_service, servers):
    """Wq = C(c,a) / (c*mu - lambda), in minutes."""
    mu = 1 / mean_service
    if arrival_rate >= servers * mu:
        return float("inf")
    c = _erlang_c_raw(arrival_rate, mean_service, servers)   # do not round before dividing
    return round(c / (servers * mu - arrival_rate), 4)

def check_littles_law(L, arrival_rate, W, tol=0.05):
    """True if L is within tol (5%) of lambda * W."""
    lw = arrival_rate * W
    if lw == 0:
        return L == 0
    return abs(L - lw) / lw <= tol

# ---------------------------------------------------------------- simulation (also the bonus part)
def multi_server_fifo(arrivals, mean_service, servers, rng):
    """FIFO c-server queue. arrivals must be sorted. Returns start, depart lists (same order)."""
    free = [0.0] * servers
    heapq.heapify(free)
    starts, departs = [], []
    for t in arrivals:
        f = heapq.heappop(free)
        s = max(t, f)
        d = s + rng.expovariate(1 / mean_service)
        heapq.heappush(free, d)
        starts.append(s)
        departs.append(d)
    return starts, departs

def clipped(a, b, T):
    """length of [a,b] inside [0,T]"""
    return max(0.0, min(b, T) - min(a, T))

def one_replication(rate, desks, points, rng, T=60.0, m_umis=1/3, m_serve=0.5):
    # arrivals in [0, T]
    arr, t = [], 0.0
    while True:
        t += rng.expovariate(rate)
        if t > T:
            break
        arr.append(t)
    s1, d1 = multi_server_fifo(arr, m_umis, desks, rng)
    # stage 2 gets people in the order they leave stage 1
    order = sorted(range(len(arr)), key=lambda i: d1[i])
    arr2 = [d1[i] for i in order]
    s2, d2 = multi_server_fifo(arr2, m_serve, points, rng)

    n = len(arr)
    out = {"arrivals": n}
    out["umis_wq"] = sum(s1[i] - arr[i] for i in range(n)) / n
    out["serve_wq"] = sum(s2[j] - arr2[j] for j in range(n)) / n
    out["umis_lq"] = sum(clipped(arr[i], s1[i], T) for i in range(n)) / T
    out["serve_lq"] = sum(clipped(arr2[j], s2[j], T) for j in range(n)) / T
    out["umis_util"] = sum(clipped(s1[i], d1[i], T) for i in range(n)) / (desks * T)
    out["serve_util"] = sum(clipped(s2[j], d2[j], T) for j in range(n)) / (points * T)
    out["total_time"] = sum(d2[j] - arr[order[j]] for j in range(n)) / n
    return out

def experiment(name, rate, desks, points, reps=10, seed=2026):
    rng = random.Random(seed)
    rows = [one_replication(rate, desks, points, rng) for _ in range(reps)]
    res = {}
    for k in rows[0]:
        vals = [r[k] for r in rows]
        m = statistics.mean(vals)
        hw = 2.262 * statistics.stdev(vals) / math.sqrt(reps)   # 95% CI half-width, 9 d.f.
        res[k] = (round(m, 4), round(hw, 4))
    print(f"\n=== {name}: rate={rate}/min, desks={desks}, serving points={points}, {reps} reps ===")
    for k, (m, hw) in res.items():
        print(f"{k:12s} {m:9.4f}  +/- {hw:.4f}")
    lam = res["arrivals"][0] / 60
    for st in ("umis", "serve"):
        ok = check_littles_law(res[f"{st}_lq"][0], lam, res[f"{st}_wq"][0])
        print(f"Little's law on {st} queue: Lq={res[st+'_lq'][0]}, lambda*Wq={round(lam*res[st+'_wq'][0],4)} -> {'OK' if ok else 'CHECK'}")
    return res

if __name__ == "__main__":
    print("ANALYTIC (steady state, M/M/c)")
    for lam in (4.0, 5.2):
        for name, ms, c in (("UMIS", 1/3, 2), ("Serve", 0.5, 3)):
            print(f"lambda={lam}: {name:5s} util={utilisation(lam, ms, c)}  "
                  f"P(wait)={erlang_c(lam, ms, c)}  Wq={mmc_wait_in_queue(lam, ms, c)}")
    experiment("1 Base", 4.0, 2, 3)
    experiment("2 Surge", 5.2, 2, 3)
    experiment("3a Surge + 3rd UMIS desk", 5.2, 3, 3)
    experiment("3b Surge + 4th serving point", 5.2, 2, 4)
    experiment("3c Surge + both", 5.2, 3, 4)
