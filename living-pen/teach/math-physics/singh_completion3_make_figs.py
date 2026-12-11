"""Figures for singh-physical-systems-completion-3.

Fig 1 -- Appendix I MCQ topic coverage: the 75 objective questions
counted by the book chapter they test. The tally was made from the
questions themselves (L19433-20447) and sums to 75; the three largest
blocks are Ch. 8 lists (20), Ch. 10 tuples (13) and Ch. 7 functions
(12), while Ch. 11 files contributes nothing -- no MCQ tests files.

Fig 2 -- sorting-method comparison on the book's own list
[12, 5, 13, 8, 9, 65] (Appendix II Q6): comparisons counted by
executing the three sorts -- insertion 9, bubble (flag method) 12,
selection 15 -- and, on the right, comparisons against n for reversed
lists, where all three methods are quadratic but with different
constants (selection always n(n-1)/2).
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT1 = "singh_completion3_fig1_mcq_topics.png"
OUT2 = "singh_completion3_fig2_sorting.png"

# Fig 1: counted from the questions in Appendix I (L19433-20447).
TOPICS = [
    ("Ch1\nintro", [1]),
    ("Ch2\ntypes", [2, 26]),
    ("Ch3\noperators", [3, 28, 29, 32, 50]),
    ("Ch4\nstrings\n+ I/O", [4, 5, 30, 31, 37, 44, 53, 75]),
    ("Ch5\nbranching", [6, 39, 40]),
    ("Ch6\nloops", [34, 45]),
    ("Ch7\nfunctions", [15, 16, 17, 18, 42, 46, 47, 48, 49, 51, 52, 74]),
    ("Ch8\nlists", [7, 8, 9, 10, 11, 12, 13, 14, 27, 33, 35, 36, 41,
                    58, 59, 60, 61, 62, 63, 64]),
    ("Ch9\ndicts\n+ sets", [19, 20, 21, 38, 43, 55, 56, 57, 72]),
    ("Ch10\ntuples", [22, 23, 24, 25, 54, 65, 66, 67, 68, 69, 70, 71, 73]),
]


def count_insertion(a):
    a = a[:]
    comp = 0
    for i in range(1, len(a)):
        v = a[i]
        j = i - 1
        while j >= 0:
            comp += 1
            if a[j] > v:
                a[j + 1] = a[j]
                j -= 1
            else:
                break
        a[j + 1] = v
    return comp


def count_bubble(a):
    a = a[:]
    comp = 0
    n = len(a)
    exchanged = True
    while exchanged:
        exchanged = False
        for i in range(n - 1):
            comp += 1
            if a[i] > a[i + 1]:
                exchanged = True
                a[i], a[i + 1] = a[i + 1], a[i]
        n -= 1
    return comp


def count_selection(a):
    a = a[:]
    comp = 0
    for i in range(len(a)):
        m = i
        for j in range(i + 1, len(a)):
            comp += 1
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return comp


def fig1():
    labels = [t[0] for t in TOPICS]
    counts = [len(t[1]) for t in TOPICS]
    assert sum(counts) == 75
    assert sorted(q for _, qs in TOPICS for q in qs) == list(range(1, 76))
    fig, ax = plt.subplots(figsize=(12, 7.5))
    bars = ax.bar(labels, counts, color="#7a5c2e")
    ax.set_ylabel("Objective questions")
    ax.set_title("Appendix I: 75 MCQs by chapter tested (Ch. 11 files: none)")
    ax.set_ylim(0, 23)
    for b, c in zip(bars, counts):
        ax.text(b.get_x() + b.get_width() / 2, c + 0.5, str(c),
                ha="center", va="bottom", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT1, dpi=100)
    plt.close(fig)


def fig2():
    book = [12, 5, 13, 8, 9, 65]
    names = ["insertion", "bubble", "selection"]
    book_counts = [count_insertion(book), count_bubble(book),
                   count_selection(book)]
    assert book_counts == [9, 12, 15]
    ns = list(range(2, 13))
    ins = [count_insertion(list(reversed(range(n)))) for n in ns]
    bub = [count_bubble(list(reversed(range(n)))) for n in ns]
    sel = [count_selection(list(reversed(range(n)))) for n in ns]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 7.5))
    bars = ax1.bar(names, book_counts, color=["#2e6b7a", "#7a5c2e", "#5c7a2e"])
    ax1.set_ylabel("Comparisons")
    ax1.set_title("Book list [12, 5, 13, 8, 9, 65]")
    ax1.set_ylim(0, 18)
    for b, c in zip(bars, book_counts):
        ax1.text(b.get_x() + b.get_width() / 2, c + 0.4, str(c),
                 ha="center", va="bottom", fontsize=12)
    ax2.plot(ns, ins, marker="o", label="insertion")
    ax2.plot(ns, bub, marker="s", label="bubble")
    ax2.plot(ns, sel, marker="^", label="selection")
    ax2.set_xlabel("n (reversed list)")
    ax2.set_ylabel("Comparisons")
    ax2.set_title("Reversed input: all three are quadratic")
    ax2.legend()
    fig.tight_layout()
    fig.savefig(OUT2, dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    print("wrote", OUT1, "and", OUT2)
