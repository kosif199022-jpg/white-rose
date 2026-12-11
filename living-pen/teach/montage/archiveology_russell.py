"""Demo for W10-131: Catherine Russell, Archiveology (Duke UP, 2018).

Builds 5 figures from numbers stated in the book itself:
  fig1 - source volume behind five archival films (films / extracts / hours)
  fig2 - Hoax Canular funnel: 200 hours of salvaged video -> 90 minutes
  fig3 - Three Disappearances of Soad Hosni: three acts across 1959-1991
  fig4 - timeline of reference archival films, 1936-2015
  fig5 - structures of archival films: episodes / acts / hours

Run:  python3 archiveology_russell.py
Output: archiveology_fig1.png .. archiveology_fig5.png (same dir)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10, "axes.titlesize": 12, "axes.labelsize": 10})

# ---------------------------------------------------------------- fig1
# Source volume (log scale: different units, labelled per bar)
labels = ["Paris 1900\n700+ films",
          "Three Disappearances\n82 films",
          "The Clock\n~100,000 extracts",
          "Hoax Canular\n200 hours",
          "Film Ist\n12 episodes"]
values = [700, 82, 100000, 200, 12]
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.bar(labels, values, color="#7b2d5b")
ax.set_yscale("log")
ax.set_ylabel("Count (log scale)")
ax.set_title("How much archive goes into one film?")
for i, v in enumerate(values):
    lab = f"{v:,}" + ("+" if i == 0 else "")
    ax.text(i, v * 1.15, lab, ha="center", fontsize=9)
ax.set_ylim(1, 400000)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "archiveology_fig1.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig2
# Hoax Canular funnel: 200 hours -> 90 minutes (12,000 min -> 90 min)
stages = ["Salvaged video\n200 hours", "Final film\n90 minutes"]
mins = [200 * 60, 90]
fig, ax = plt.subplots(figsize=(8, 4.0))
ax.bar(stages, mins, color=["#c9a227", "#2e5e4e"])
ax.set_yscale("log")
ax.set_ylabel("Minutes (log scale)")
ax.set_title("Hoax Canular: 200 hours of video becomes 90 minutes")
for i, v in enumerate(mins):
    ax.text(i, v * 1.2, f"{v:,} min", ha="center", fontsize=10)
ax.set_ylim(10, 40000)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "archiveology_fig2.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig3
# Three Disappearances: three acts mapped to career + political dates
acts = ["Act 1: Memory\n1959-1967", "Act 2: Dream\n1967-1973",
        "Act 3: Delirium\n1973-1991"]
starts = [1959, 1967, 1973]
ends = [1967, 1973, 1991]
fig, ax = plt.subplots(figsize=(10, 3.8))
y = np.arange(len(acts))
ax.barh(y, np.array(ends) - np.array(starts),
         left=starts, height=0.5, color="#7b2d5b")
for i, (s, e) in enumerate(zip(starts, ends)):
    ax.text((s + e) / 2, i, f"{s}-{e}", ha="center", va="center",
            color="white", fontsize=10)
for yr, lab in [(1967, "Six-Day War 1967"), (1973, "Yom Kippur War 1973"),
                (1991, "Gulf War 1991")]:
    ax.axvline(yr, color="#c9a227", linestyle="--", linewidth=1)
    ax.text(yr, 2.75, lab, ha="center", fontsize=8, color="#8a6d00")
ax.set_yticks(y)
ax.set_yticklabels(acts)
ax.set_xlabel("Year")
ax.set_xlim(1955, 1995)
ax.set_title("Three Disappearances of Soad Hosni: acts against history")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "archiveology_fig3.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig4
# Timeline of reference archival films named in the book
films = [("Rose Hobart", 1936), ("Paris 1900", 1947), ("A Movie", 1958),
         ("The Exiles", 1961), ("La Jetee", 1962), ("Home Stories", 1990),
         ("Meeting Two Queens", 1991), ("Phoenix Tapes", 1999),
         ("() Parentheses", 2003), ("LA Plays Itself", 2003),
         ("World Mirror Cinema", 2005), ("Kristall", 2006),
         ("The Clock", 2010), ("Three Disappearances", 2011),
         ("Hoax Canular", 2013), ("Recollection", 2015)]
years = [f[1] for f in films]
names = [f[0] for f in films]
fig, ax = plt.subplots(figsize=(14, 6))
ax.scatter(years, np.zeros(len(years)), s=90, color="#7b2d5b", zorder=3)
offsets = [0.09, -0.13, 0.22, -0.26]
for i, (nm, yr) in enumerate(films):
    off = offsets[i % 4]
    va = "bottom" if off > 0 else "top"
    ax.annotate(f"{nm}\n{yr}", (yr, 0), xytext=(yr, off),
                ha="center", va=va, fontsize=7,
                arrowprops=dict(arrowstyle="-", color="#9aa0a6", lw=0.7))
ax.axhline(0, color="#2e5e4e", linewidth=1.5)
ax.set_xlim(1932, 2019)
ax.set_ylim(-0.38, 0.38)
ax.set_yticks([])
ax.set_xlabel("Year")
ax.set_title("Reference archival films in Archiveology, 1936-2015")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "archiveology_fig4.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig5
# Structures: episodes / acts / hours of four archival works
works = ["Film Ist\n12 episodes", "Phoenix Tapes\n6 episodes",
         "Three Disappearances\n3 acts", "The Clock\n24 hours"]
counts = [12, 6, 3, 24]
fig, ax = plt.subplots(figsize=(9, 4.0))
ax.bar(works, counts, color=["#2e5e4e", "#7b2d5b", "#c9a227", "#4a6fa5"])
ax.set_ylabel("Episodes / acts / hours")
ax.set_title("How archival films are structured")
for i, v in enumerate(counts):
    ax.text(i, v + 0.6, str(v), ha="center", fontsize=10)
ax.set_ylim(0, 27)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "archiveology_fig5.png"), dpi=120)
plt.close(fig)

print("OK: archiveology_fig1.png .. archiveology_fig5.png written to", HERE)
