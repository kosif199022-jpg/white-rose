"""تطور التعاون — محاكاة لعبة السجين المتكررة وبطولات المثل بالمثل.
Evolution of Cooperation — iterated Prisoner's Dilemma / tit-for-tat simulations.

مبني بكلماتنا من أفكار روبرت أكسلرود في «تطور التعاون» (الطبعة المنقحة 2006):
مصفوفة العوائد (إغراء 5، مكافأة 3، عقاب 1، خسارة 0)، بطولة الحاسوب
(الجولة الأولى 14 مشاركًا + عشوائي، 200 خطوة؛ الثانية 62 مشاركًا)،
معامل الخصم وظل المستقبل، الاستقرار الجماعي، الغزو بالعناقيد،
المحاكاة البيئية عبر الأجيال، والانتشار الإقليمي بالتقليد.

التشغيل: python3 evolution_of_cooperation_axelrod.py
يخرج برمز 0، ويطبع اختبارات ذاتية، ويكتب 5 لوحات في teach/thinking/.
"""

import math
import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import arabic_reshaper
from bidi.algorithm import get_display

# Arabic shaping for figures: matplotlib does not shape Arabic on its own,
# so every Arabic string drawn in a figure is reshaped + bidi-ordered first.
_RESHAPER = arabic_reshaper.ArabicReshaper(
    configuration={"delete_harakat": False, "support_ligatures": True}
)


def ar(text):
    """Return the reshaped, bidi-ordered form of *text* for matplotlib."""
    return "\n".join(get_display(_RESHAPER.reshape(line)) for line in str(text).split("\n"))


plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

HERE = os.path.dirname(os.path.abspath(__file__))

# العوائد القياسية في الكتاب: T=5 إغراء، R=3 مكافأة، P=1 عقاب، S=0 خسارة.
T, R, P, S = 5.0, 3.0, 1.0, 0.0
C, D = 1, 0  # تعاون = 1، خيانة = 0

PAYOFF = {(C, C): (R, R), (C, D): (S, T), (D, C): (T, S), (D, D): (P, P)}


# ---------------------------------------------------------------- استراتيجيات
def strat_tft(me, opp):
    """المثل بالمثل: ابدأ بالتعاون، ثم افعل ما فعله الخصم في الخطوة السابقة."""
    return C if not opp else opp[-1]


def strat_all_c(me, opp):
    return C


def strat_all_d(me, opp):
    return D


def strat_random(me, opp, rng):
    return rng.choice([C, D])


def strat_joss(me, opp, rng):
    """نسخة المثل بالمثل مع خيانة عشوائية بنسبة 10% بعد تعاون الخصم."""
    if not opp:
        return C
    if opp[-1] == C and rng.random() < 0.10:
        return D
    return opp[-1]


def strat_tft2t(me, opp):
    """المثل بالمثل المتسامح: لا تخن إلا بعد خيانتين متتاليتين من الخصم."""
    if len(opp) < 2:
        return C
    return D if opp[-1] == D and opp[-2] == D else C


def strat_grim(me, opp):
    """الانتقام الدائم: تعاون حتى أول خيانة، ثم خيانة إلى الأبد."""
    return D if D in opp else C


def strat_tester(me, opp):
    """المختبِر: اخن في الخطوة الأولى؛ إن رد الخصم بالخيانة اعتذر والعب مثلًا بمثل،
    وإلا فتعاون خطوتين ثم اخن كل خطوة ثانية."""
    if not opp:
        return D
    if D in opp:
        return C if len(opp) == 1 else strat_tft(me, opp)
    n = len(opp)
    if n < 3:
        return C
    return D if n % 2 == 1 else C


def strat_generous_tft(me, opp, rng):
    """المثل بالمثل الكريم: سامح خيانة واحدة من كل عشر تقريبًا."""
    if not opp:
        return C
    if opp[-1] == D and rng.random() < 0.10:
        return C
    return opp[-1]


def strat_pavlov(me, opp):
    """الفائز يبقى والخاسر يبدل: كرر خطوتك إن نلت مكافأة أو إغراءً، وبدّلها إن نلت عقابًا أو خسارة."""
    if not me:
        return C
    last_me, last_opp = me[-1], opp[-1]
    return last_me if PAYOFF[(last_me, last_opp)][0] >= R else 1 - last_me


STRATEGIES = {
    "المثل بالمثل": strat_tft,
    "تعاون دائم": strat_all_c,
    "خيانة دائمة": strat_all_d,
    "عشوائي": None,  # يحتاج مولد أرقام
    "جوس (مخادع)": None,
    "مثل بمثل مرتين": strat_tft2t,
    "انتقام دائم": strat_grim,
    "المختبِر": strat_tester,
    "مثل كريم": None,
    "بافلوف": strat_pavlov,
}


def call_strategy(name, me, opp, rng):
    if name == "عشوائي":
        return strat_random(me, opp, rng)
    if name == "جوس (مخادع)":
        return strat_joss(me, opp, rng)
    if name == "مثل كريم":
        return strat_generous_tft(me, opp, rng)
    return STRATEGIES[name](me, opp)


def play(a, b, moves=200, rng=None):
    """مباراة واحدة بين استراتيجيتين؛ تعيد (نقاط أ، نقاط ب، تاريخ أ، تاريخ ب)."""
    rng = rng or random.Random(0)
    ha, hb = [], []
    sa = sb = 0.0
    for _ in range(moves):
        ma = call_strategy(a, ha, hb, rng)
        mb = call_strategy(b, hb, ha, rng)
        pa, pb = PAYOFF[(ma, mb)]
        sa += pa
        sb += pb
        ha.append(ma)
        hb.append(mb)
    return sa, sb, ha, hb


def tournament(moves=200, reps=5, seed=7):
    """بطولة دائرية كاملة: كل استراتيجية ضد كل استراتيجية (ومنها ضد توأمها)."""
    names = list(STRATEGIES)
    scores = {n: 0.0 for n in names}
    games = 0
    for i, a in enumerate(names):
        for j, b in enumerate(names[i:], start=i):
            tot_a = tot_b = 0.0
            for r in range(reps):
                rng = random.Random(seed + 1000 * r + 17 * i + j)
                sa, sb, _, _ = play(a, b, moves=moves, rng=rng)
                tot_a += sa
                tot_b += sb
            scores[a] += tot_a / reps
            scores[b] += tot_b / reps
            games += 1
    n_opp = len(names)
    return {n: scores[n] / n_opp for n in names}, games


def discounted_value(strategy_vs_tft, w, moves=400):
    """القيمة المخصومة لاستراتيجية ضد المثل بالمثل عند معامل خصم w."""
    if strategy_vs_tft == "always_cooperate":
        return R / (1 - w)
    if strategy_vs_tft == "always_defect":
        return T + w * P / (1 - w)
    if strategy_vs_tft == "alternate":
        return (T + w * S) / (1 - w * w)
    raise ValueError(strategy_vs_tft)


def critical_w():
    """عتبة استقرار المثل بالمثل: أكبر (T-R)/(T-P) و (T-R)/(R-S) — وتساوي 2/3 هنا."""
    return max((T - R) / (T - P), (T - R) / (R - S))


def ecological(names, gens=120, seed=3):
    """محاكاة بيئية: حصة كل استراتيجية في الجيل التالي تتناسب مع نقاطها."""
    rng = random.Random(seed)
    shares = {n: 1.0 / len(names) for n in names}
    history = {n: [] for n in names}
    # مصفوفة نقاط ثابتة (مباراة 200 خطوة، متوسط 3 تكرارات)
    matrix = {}
    for a in names:
        for b in names:
            tot = 0.0
            for r in range(3):
                sa, _, _, _ = play(a, b, moves=200, rng=random.Random(r))
                tot += sa
            matrix[(a, b)] = tot / 3.0
    for _ in range(gens):
        for n in names:
            history[n].append(shares[n])
        fitness = {}
        for a in names:
            fitness[a] = sum(shares[b] * matrix[(a, b)] for b in names)
        mean_fit = sum(shares[a] * fitness[a] for a in names)
        shares = {a: shares[a] * fitness[a] / mean_fit for a in names}
    return history


def territorial(names, size=20, gens=30, seed=11):
    """شبكة إقليمية: كل خلية تلعب مع جيرانها الأربعة وتقلد أنجح جار."""
    rng = random.Random(seed)
    grid = np.array([[rng.randrange(len(names)) for _ in range(size)] for _ in range(size)])
    coop_share = []
    for _ in range(gens):
        coop_share.append(float(np.mean([names[i] != "خيانة دائمة" for i in grid.flat])))
        scores = np.zeros((size, size))
        for x in range(size):
            for y in range(size):
                tot = 0.0
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = (x + dx) % size, (y + dy) % size
                    sa, _, _, _ = play(names[grid[x, y]], names[grid[nx, ny]],
                                       moves=30, rng=random.Random(x * 31 + y))
                    tot += sa
                scores[x, y] = tot / 4.0
        new = grid.copy()
        for x in range(size):
            for y in range(size):
                neigh = [(x, y)] + [((x + dx) % size, (y + dy) % size)
                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                bx, by = max(neigh, key=lambda p: scores[p])
                if scores[bx, by] > scores[x, y]:
                    new[x, y] = grid[bx, by]
        grid = new
    return grid, coop_share


# ---------------------------------------------------------------- اختبارات ذاتية
def self_test():
    checks = []
    sa, sb, _, _ = play("المثل بالمثل", "المثل بالمثل", moves=200)
    checks.append(("مثل ضد مثل = 600 نقطة", abs(sa - 600) < 1e-9 and abs(sb - 600) < 1e-9))
    sa, sb, _, _ = play("خيانة دائمة", "المثل بالمثل", moves=200)
    checks.append(("خيانة دائمة ضد مثل = 204 (5 + 199×1)", abs(sa - 204) < 1e-9))
    sa, sb, _, _ = play("خيانة دائمة", "خيانة دائمة", moves=200)
    checks.append(("خيانة ضد خيانة = 200 نقطة", abs(sa - 200) < 1e-9))
    # المثل بالمثل لا يتفوق على خصمه أبدًا في مباراة واحدة
    ok = True
    for opp in STRATEGIES:
        sa, sb, _, _ = play("المثل بالمثل", opp, moves=200, rng=random.Random(1))
        if sa > sb + 1e-9:
            ok = False
    checks.append(("المثل بالمثل لا يتفوق على خصمه في أي مباراة", ok))
    checks.append(("عتبة الاستقرار w* = 2/3", abs(critical_w() - 2 / 3) < 1e-9))
    checks.append(("قيمة التعاون المتبادل عند w=0.9 تساوي 30",
                   abs(discounted_value("always_cooperate", 0.9) - 30) < 1e-9))
    checks.append(("قيمة الخيانة الدائمة ضد مثل عند w=0.9 تساوي 14",
                   abs(discounted_value("always_defect", 0.9) - 14) < 1e-9))
    checks.append(("قيمة التناوب ضد مثل عند w=0.9 تساوي 26.3 تقريبًا",
                   abs(discounted_value("alternate", 0.9) - 26.3) < 0.05))
    checks.append(("قيمة التناوب ضد مثل عند w=0.3 تساوي 5.5 تقريبًا "
                   "(5/(1-0.3^2) = 5.49)",
                   abs(discounted_value("alternate", 0.3) - 5.5) < 0.05))
    passed = sum(1 for _, c in checks if c)
    for name, c in checks:
        print(f"  [{'OK' if c else 'FAIL'}] {name}")
    print(f"self-test: {passed}/{len(checks)} checks passed")
    assert passed == len(checks), "self-test failed"
    return passed


# ---------------------------------------------------------------- اللوحات
def fig_payoff():
    fig, ax = plt.subplots(figsize=(6.5, 5.2))
    mat = np.array([[R, S], [T, P]])
    im = ax.imshow(mat, cmap="RdYlGn", vmin=0, vmax=5)
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels([ar("الخصم يتعاون"), ar("الخصم يخون")])
    ax.set_yticklabels([ar("أنت تتعاون"), ar("أنت تخون")])
    labels = [[ar("R=3\nمكافأة"), ar("S=0\nخسارة")], [ar("T=5\nإغراء"), ar("P=1\nعقاب")]]
    for i in range(2):
        for j in range(2):
            ax.text(j, i, labels[i][j], ha="center", va="center", fontsize=13,
                    fontweight="bold")
    ax.set_title(ar("مصفوفة لعبة السجين (T=5 > R=3 > P=1 > S=0)\n"
                    "الخيانة أفضل في الخطوة الواحدة، والتعاون المتبادل أفضل للجميع"))
    fig.colorbar(im, ax=ax, label=ar("نقاطك"))
    fig.tight_layout()
    path = os.path.join(HERE, "evolution_of_cooperation_fig1_payoff_matrix.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_tournament(scores):
    names = list(scores)
    vals = [scores[n] for n in names]
    order = np.argsort(vals)[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    colors = ["#2e7d32" if n in ("المثل بالمثل", "مثل بمثل مرتين", "مثل كريم")
              else "#c62828" if n in ("خيانة دائمة", "جوس (مخادع)")
              else "#78909c" for n in names]
    ax.barh([ar(names[i]) for i in order], [vals[i] for i in order],
            color=[colors[i] for i in order])
    ax.axvline(600, color="green", linestyle="--", label=ar("تعاون متبادل كامل (600)"))
    ax.axvline(200, color="red", linestyle="--", label=ar("خيانة متبادلة كاملة (200)"))
    ax.set_xlabel(ar("متوسط النقاط في المباراة (200 خطوة)"))
    ax.set_title(ar("بطولة دائرية محاكاة: المثل بالمثل يفوز رغم أنه لا يتفوق على أحد\n"
                    "في مباراة واحدة — يفوز باستدراج التعاون لا بهزيمة الخصم"))
    ax.legend(fontsize=9)
    fig.tight_layout()
    path = os.path.join(HERE, "evolution_of_cooperation_fig2_tournament_scores.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_shadow():
    ws = np.linspace(0.01, 0.99, 200)
    coop = [discounted_value("always_cooperate", w) for w in ws]
    defect = [discounted_value("always_defect", w) for w in ws]
    alt = [discounted_value("alternate", w) for w in ws]
    fig, ax = plt.subplots(figsize=(8, 5.2))
    ax.plot(ws, coop, label=ar("تعاون دائم ضد المثل بالمثل"), linewidth=2)
    ax.plot(ws, defect, label=ar("خيانة دائمة ضد المثل بالمثل"), linewidth=2)
    ax.plot(ws, alt, label=ar("تناوب خيانة/تعاون ضد المثل بالمثل"), linewidth=2)
    ax.axvline(2 / 3, color="black", linestyle="--",
               label=ar("عتبة الاستقرار w* = 2/3"))
    ax.fill_between(ws, 0, 60, where=(ws >= 2 / 3), color="green", alpha=0.08)
    ax.set_xlabel(ar("معامل الخصم w — أهمية الخطوة التالية بالنسبة إلى الحالية"))
    ax.set_ylabel(ar("القيمة المخصومة الكلية"))
    ax.set_title(ar("ظل المستقبل: التعاون لا يستقر إلا إذا كان الغد مهمًا بما يكفي\n"
                    "عند w=0.9: تعاون=30، تناوب=26.3، خيانة دائمة=14 — وعند w=0.3 ينقلب الترتيب"))
    ax.set_ylim(0, 60)
    ax.legend(fontsize=9, loc="upper left")
    fig.tight_layout()
    path = os.path.join(HERE, "evolution_of_cooperation_fig3_shadow_of_future.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_ecological(history):
    fig, ax = plt.subplots(figsize=(8, 5.2))
    for name, series in history.items():
        ax.plot(series, label=ar(name), linewidth=2 if name == "المثل بالمثل" else 1.2)
    ax.set_xlabel(ar("الجيل"))
    ax.set_ylabel(ar("حصة الاستراتيجية في السكان"))
    ax.set_title(ar("محاكاة بيئية (100+ جيل): الناجح يتكاثر، والمستغِل يموت مع فريسته\n"
                    "الخيانة الدائمة تزدهر أولًا ثم تختنق حين لا يبقى من تستغله"))
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    path = os.path.join(HERE, "evolution_of_cooperation_fig4_ecological_generations.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_territorial(grid, coop_share, names):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), constrained_layout=True)
    cmap = plt.get_cmap("tab10")
    axes[0].imshow(grid, cmap=cmap, vmin=0, vmax=len(names) - 1)
    axes[0].set_title(ar("الشبكة الإقليمية بعد 30 جيلًا"))
    axes[0].set_xticks([])
    axes[0].set_yticks([])
    axes[1].plot(coop_share, linewidth=2)
    axes[1].set_xlabel(ar("الجيل"))
    axes[1].set_ylabel(ar("حصة الخلايا غير الخائنة دائمًا"))
    axes[1].set_title(ar("التعاون ينتشر إقليميًا"))
    axes[1].set_ylim(0, 1.05)
    path = os.path.join(HERE, "evolution_of_cooperation_fig5_territorial_grid.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def main():
    print("== تطور التعاون — محاكاة ==")
    passed = self_test()
    names = list(STRATEGIES)
    scores, games = tournament()
    print(f"بطولة دائرية: {len(names)} استراتيجية، {games} زوج مباريات")
    for n in sorted(scores, key=scores.get, reverse=True):
        print(f"  {n}: {scores[n]:.1f}")
    winner = max(scores, key=scores.get)
    print(f"الفائز في المحاكاة: {winner}")
    nice = {"المثل بالمثل", "مثل بمثل مرتين", "مثل كريم", "تعاون دائم"}
    # كما في الكتاب: قاعدة أكثر تسامحًا من المثل بالمثل كان يمكن أن تفوز
    # في بيئة الجولة الأولى؛ المهم أن الفائز لطيف وأن الخيانة الدائمة في القاع.
    assert winner in nice, "expected a nice rule to win the simulated tournament"
    assert scores["خيانة دائمة"] < scores["المثل بالمثل"]
    assert scores["جوس (مخادع)"] < scores["المثل بالمثل"]

    history = ecological(names, gens=120)
    grid, coop_share = territorial(names, size=20, gens=30)

    paths = [
        fig_payoff(),
        fig_tournament(scores),
        fig_shadow(),
        fig_ecological(history),
        fig_territorial(grid, coop_share, names),
    ]
    for p in paths:
        print(f"  wrote {os.path.basename(p)} ({os.path.getsize(p)} bytes)")
    print(f"done: {passed} self-tests passed, 5 figures written, exit 0")


if __name__ == "__main__":
    main()
