
from math import factorial

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

from omnetpp.scave import results


# --------------------------------------------------
# Parametri simulacije
# --------------------------------------------------

C = 4
MU = 1.0
N_REPEATS = 10

CFGS = [
    "MMC",
    "Random",
    "RoundRobin",
    "ShortestQueue",
    "BestOfTwo"
]

results.set_inputs([
    "results/*.sca",
    "results/*.vec"
])


# --------------------------------------------------
# Nalaganje rezultatov
# --------------------------------------------------

def load_scalars(flt):
    df = results.get_scalars(
        flt,
        include_itervars=True,
        include_runattrs=True
    )

    df["rho"] = df["rho"].astype(float)

    return df[df.configname.isin(CFGS)]


# --------------------------------------------------
# Teoretične vrednosti
# W = povprečni čas čakanja v vrsti
# --------------------------------------------------

def wq_mmc(rho):
    # M/M/4 - Erlang C

    a = C * rho

    s = sum(a**k / factorial(k) for k in range(C))

    top = a**C / factorial(C) / (1 - rho)

    p_wait = top / (s + top)

    return p_wait / (C * MU * (1 - rho))


def wq_mm1(rho):
    # M/M/1, lambda posamezne vrste = lambda_skupni / 4

    return rho / (MU * (1 - rho))


# --------------------------------------------------
# Intervali zaupanja
# --------------------------------------------------

def ci(x):
    x = np.asarray(x)

    n = len(x)

    return (
        stats.t.ppf(0.975, n - 1)
        * x.std(ddof=1)
        / np.sqrt(n)
    )


def diff_ci(x, y):
    # Welchov interval zaupanja za razliko povprečij

    x = np.asarray(x)
    y = np.asarray(y)

    vx = x.var(ddof=1) / len(x)
    vy = y.var(ddof=1) / len(y)

    df = (vx + vy)**2 / (
        vx**2 / (len(x) - 1)
        + vy**2 / (len(y) - 1)
    )

    half = stats.t.ppf(0.975, df) * np.sqrt(vx + vy)

    return x.mean() - y.mean(), half


# --------------------------------------------------
# Povprečni čas čakanja
# --------------------------------------------------

sc = load_scalars(
    'module =~ "*.sink" AND name =~ "totalQueueingTime:mean"'
)

runs = {
    key: group.value.to_numpy()
    for key, group in sc.groupby(["configname", "rho"])
}

rhos = sorted(sc.rho.unique())


# Preverjanje števila ponovitev

print("\nŠTEVILO PONOVITEV")

for cfg in CFGS:
    for rho in rhos:
        n = len(runs[(cfg, rho)])

        print(f"{cfg:15} rho={rho:<5} n={n}")

        assert n >= N_REPEATS, (
            f"Premalo ponovitev: {cfg}, rho={rho}, n={n}"
        )


# --------------------------------------------------
# Stabilnost sistema
# Vsaka strežna enota mora imeti rho < 1
# --------------------------------------------------

busy = load_scalars(
    'name =~ "busy:timeavg"'
)

assert not busy.empty, (
    "Statistika busy:timeavg ni bila najdena. "
    "Preveri zapisovanje statistike v OMNeT++."
)

# Ne povprečimo različnih strežnikov!
# Vsak zapis predstavlja eno strežno enoto v eni ponovitvi.

bad = busy[busy.value >= 1]

if not bad.empty:
    print("\nSTREŽNIKI Z ZASEDENOSTJO >= 1:")
    print(
        bad[
            ["configname", "rho", "module", "value"]
        ].to_string(index=False)
    )
else:
    print("\nVsi strežniki imajo zasedenost < 1.")

util = busy.groupby(
    ["configname", "rho", "module"]
).value.agg(["mean", "max"])

print("\nIZKORIŠČENOST POSAMEZNIH STREŽNIH ENOT")

print(util.round(4))

print("\nNajvečja izmerjena izkoriščenost:",
      round(busy.value.max(), 4))

unit_counts = busy.groupby(
    ["configname", "rho"]
).module.nunique()

print("\nŠTEVILO ZAZNANIH STREŽNIH ENOT")
print(unit_counts)

assert (unit_counts == C).all(), (
    "Za nekatere konfiguracije niso bile zaznane vse štiri strežne enote."
)
# --------------------------------------------------
# 1. Primerjava s teorijo
# MMC -> M/M/4
# Random -> M/M/1 z lambda/4
# --------------------------------------------------

print("\n1. PRIMERJAVA S TEORIJO")

theory = {
    "MMC": wq_mmc,
    "Random": wq_mm1
}

for cfg, formula in theory.items():

    for rho in rhos:

        x = runs[(cfg, rho)]

        mean = x.mean()
        half = ci(x)

        theoretical = formula(rho)

        inside = (
            abs(mean - theoretical) <= half
        )

        status = "V INTERVALU" if inside else "IZVEN"

        print(
            f"{cfg:10} rho={rho:<5} "
            f"W={mean:8.4f} +/- {half:.4f} "
            f"teorija={theoretical:8.4f} "
            f"{status}"
        )


# --------------------------------------------------
# 2. Graf W(rho) za vseh pet konfiguracij
# --------------------------------------------------

print("\n2. GRAF W(rho)")

fig, ax = plt.subplots(figsize=(8, 5))

for cfg in CFGS:

    means = [
        runs[(cfg, rho)].mean()
        for rho in rhos
    ]

    errors = [
        ci(runs[(cfg, rho)])
        for rho in rhos
    ]

    ax.errorbar(
        rhos,
        means,
        yerr=errors,
        marker="o",
        capsize=3,
        label=cfg
    )


# Teoretični krivulji

rr = np.linspace(min(rhos), max(rhos), 200)

ax.plot(
    rr,
    [wq_mmc(r) for r in rr],
    "k--",
    label="Teorija M/M/4"
)

ax.plot(
    rr,
    [wq_mm1(r) for r in rr],
    "k:",
    label="Teorija M/M/1 (lambda/4)"
)

ax.set(
    xlabel="rho",
    ylabel="W [s]",
    title="Povprečni čas čakanja v odvisnosti od rho",
    yscale="log"
)

ax.legend()
ax.grid(True, alpha=0.3)

fig.savefig("w_rho.png", dpi=150, bbox_inches="tight")


# --------------------------------------------------
# 3. Približevanje skupni vrsti M/M/4
# --------------------------------------------------

print("\n3. PRIBLIŽEVANJE M/M/4")

fig, ax = plt.subplots(figsize=(8, 5))

for cfg in ["ShortestQueue", "BestOfTwo"]:

    differences = []
    errors = []

    for rho in rhos:

        mmc = runs[("MMC", rho)]
        random = runs[("Random", rho)]
        x = runs[(cfg, rho)]

        # Absolutna razlika glede na M/M/4

        d, h = diff_ci(x, mmc)

        # Kolikšen delež razlike Random -> MMC
        # je algoritem zaprl?

        denominator = random.mean() - mmc.mean()

        if denominator <= 0:
            closed = np.nan
        else:
            closed = (
                (random.mean() - x.mean())
                / denominator
                * 100
            )

        print(
            f"{cfg:15} rho={rho:<5} "
            f"W-W_MMc={d:8.4f} +/- {h:.4f} "
            f"W/W_MMc={x.mean()/mmc.mean():6.3f} "
            f"zaprta razlika={closed:6.1f} %"
        )

        differences.append(d)
        errors.append(h)

    ax.errorbar(
        rhos,
        differences,
        yerr=errors,
        marker="o",
        capsize=3,
        label=cfg
    )


ax.axhline(0, color="black", linestyle="--", linewidth=0.8)

ax.set(
    xlabel="rho",
    ylabel="W - W(M/M/4) [s]",
    title="Razlika med usmerjanjem in skupno vrsto M/M/4"
)

ax.legend()
ax.grid(True, alpha=0.3)

fig.savefig("diff_mmc.png", dpi=150, bbox_inches="tight")


# --------------------------------------------------
# 4. Analiza ogrevanja (Warmup)
# --------------------------------------------------

print("\n4. ANALIZA OGREVANJA")

print("\nNalagam Warmup vektorje...")

results.set_inputs(["results-warmup/*.vec"])

vec = results.get_vectors(
    'module =~ "*.sink" AND name =~ "totalQueueingTime:vector"',
    include_runattrs=True
)

print("Število najdenih vektorjev:", len(vec))

assert len(vec) > 0, "Warmup vektorji niso bili najdeni."

vec = vec[vec.configname == "Warmup"]

assert len(vec) > 0, "Warmup vektorji niso bili najdeni."


# Časovni intervali po 100 sekund

bins = np.arange(0, 10001, 100)

curves = []

for t, v in zip(vec.vectime, vec.vecvalue):

    idx = np.digitize(t, bins) - 1

    valid = (idx >= 0) & (idx < len(bins) - 1)

    idx = idx[valid]
    values = v[valid]

    sums = np.bincount(
        idx,
        weights=values,
        minlength=len(bins) - 1
    )

    counts = np.bincount(
        idx,
        minlength=len(bins) - 1
    )

    means = np.divide(
        sums,
        counts,
        out=np.full(len(bins) - 1, np.nan),
        where=counts > 0
    )

    curves.append(means)


# Povprečje desetih ponovitev
# Prazni intervali se ne štejejo kot nič.

avg = np.nanmean(curves, axis=0)

mid = (bins[:-1] + bins[1:]) / 2


# Drseče povprečje petih intervalov

W = 5

sm = (
    pd.Series(avg)
    .rolling(W, center=True, min_periods=1)
    .mean()
    .to_numpy()
)


fig, ax = plt.subplots(figsize=(8, 5))

ax.plot(
    mid,
    avg,
    alpha=0.4,
    label="Povprečje 10 ponovitev (100 s)"
)

ax.plot(
    mid,
    sm,
    label=f"Drseče povprečje ({W} oken)"
)

ax.axhline(
    wq_mm1(0.95),
    color="black",
    linestyle=":",
    label="Stacionarna teorija M/M/1"
)

ax.axvline(
    500,
    color="red",
    linestyle="--",
    label="Predlagani warmup = 500 s"
)

ax.set(
    xlabel="Čas [s]",
    ylabel="Povprečni čas čakanja [s]",
    title="Analiza ogrevanja: Random, rho = 0.95"
)

ax.legend()
ax.grid(True, alpha=0.3)

fig.savefig("warmup.png", dpi=150, bbox_inches="tight")

plt.show()
