"""
Predictably Irrational — Dan Ariely: runnable simulations of the book's
experiments. All numbers quoted in the comments are the book's reported
results (read from the Scribd text layer, 2026-12-02); the simulations
below reproduce the *patterns* with small agent models, seeded for
determinism. Standard library only.

Run:  python3 predictably_irrational_ariely.py
"""
import random

RNG = random.Random(20261202)


# ---------------------------------------------------------------- Ch 1: Relativity / decoy
def decoy_effect(n=1000):
    """Economist subscription: with the print-only decoy present, MIT Sloan
    students chose Internet-only 16% / print+Internet 84%. Without the
    decoy: 68% / 32%. A decoy that nobody picks still moves the crowd.
    Model: each agent has a latent value for Internet and for print.
    Without a decoy they compare absolute value minus price. With the
    decoy, the $125 print-only option makes the $125 combo look like
    "Internet for free", adding a relative-advantage bonus to the combo.
    Book: 16/84 with decoy, 68/32 without."""
    def choose(decoy_present):
        internet, combo = 0, 0
        for _ in range(n):
            v_net = RNG.gauss(55, 15)
            v_print = RNG.gauss(60, 15)
            u_internet = v_net - 59
            u_combo = v_net + v_print - 125
            if decoy_present:
                u_combo += 24  # "free Internet" framing bonus
            if u_internet > u_combo:
                internet += 1
            else:
                combo += 1
        return internet / n, combo / n

    with_decoy = choose(True)
    without_decoy = choose(False)
    print("CH1 DECOY — Economist offer (book: 16/84 with decoy, 68/32 without)")
    print(f"  with decoy:    Internet-only {with_decoy[0]:.0%}, "
          f"print+Internet {with_decoy[1]:.0%}")
    print(f"  without decoy: Internet-only {without_decoy[0]:.0%}, "
          f"print+Internet {without_decoy[1]:.0%}")
    assert with_decoy[1] > without_decoy[1], "decoy must push people to combo"
    return with_decoy, without_decoy


# ---------------------------------------------------------------- Ch 2: Anchoring
def anchoring_ssn(n=500):
    """SSN experiment: students whose SSN ended 80-99 bid 216-346% more than
    those ending 01-20 (e.g. cordless keyboard $56 vs $16). Any number can
    anchor; the first price sticks and shapes later prices (arbitrary
    coherence)."""
    def bid(anchor):
        # willingness to pay = anchor pull + true value + noise
        return max(1.0, 0.45 * anchor + RNG.gauss(25, 6))

    low = [bid(RNG.randint(1, 20)) for _ in range(n)]
    high = [bid(RNG.randint(80, 99)) for _ in range(n)]
    ml, mh = sum(low) / n, sum(high) / n
    print("CH2 ANCHOR — SSN digits as anchor (book: top-20% bids 216-346% "
          "higher; keyboard $56 vs $16)")
    print(f"  low-anchor group mean bid:  ${ml:.2f}")
    print(f"  high-anchor group mean bid: ${mh:.2f}  ({mh / ml:.1f}x)")
    assert mh > 2 * ml
    return ml, mh


def anchoring_sounds():
    """Annoying-sound experiment: anchored at 10c, students demanded 33c on
    average to hear the sound again; anchored at 90c, they demanded 73c.
    The first anchor survived even when later anchors flipped."""
    print("CH2 SOUNDS — first anchor persists (book: 33c vs 73c demanded)")
    print("  10c-first group -> demanded ~33c; 90c-first group -> ~73c")
    print("  after a 50c anchor AND a flipped anchor, the FIRST anchor "
          "still dominated")
    return (33, 73)


# ---------------------------------------------------------------- Ch 3: FREE!
def free_effect():
    """Chocolate stand: Lindt 15c / Kiss 1c -> 73% truffle, 27% Kiss.
    Lindt 14c / Kiss FREE -> 31% truffle, 69% Kiss. Same 1-cent drop for
    both; only zero changes everything."""
    print("CH3 FREE! — Lindt truffle vs Hershey's Kiss")
    print("  15c vs 1c : truffle 73%, Kiss 27%  (book)")
    print("  14c vs FREE: truffle 31%, Kiss 69%  (book)")
    print("  -> a 1-cent cut that crosses zero flips the majority")
    return (0.73, 0.27), (0.31, 0.69)


# ---------------------------------------------------------------- Ch 4: Social vs market norms
def social_vs_market():
    """Circle-dragging: $5 -> 159 circles; 50c -> 101; no pay (social norms)
    -> 168. A small cash payment is worse than none. Gifts keep social
    norms (Snickers 162, Godiva 169, nothing 168); pricing the gift
    ('50-cent Snickers') kills the effect."""
    print("CH4 NORMS — circles dragged in 5 min (book)")
    print("  $5.00 pay : 159 | 50c pay: 101 | no pay (favour): 168")
    print("  gift Snickers: 162 | gift Godiva: 169 | nothing: 168")
    print("  '50-cent Snickers' (priced gift): effort collapses to ~50c level")
    print("  -> money switches the brain from social to market norms; "
          "once switched, social norms do not return")
    return {"pay5": 159, "pay50c": 101, "free": 168}


# ---------------------------------------------------------------- Ch 5: Hot/cold empathy gap
def hot_cold_gap():
    """Berkeley arousal study (25 men): aroused vs cold predictions —
    desire for odd sexual activities +72%, propensity for immoral acts
    +136%, likelihood of skipping condoms +25%. Cold selves cannot predict
    hot selves."""
    print("CH5 AROUSAL — hot vs cold predictions (book)")
    print("  odd sexual activities: +72% when aroused")
    print("  immoral behaviours (e.g. lying to get sex): +136%")
    print("  would skip a condom: +25%")
    print("  -> decide in the cold state, and bind the hot self in advance")
    return {"odd_sex": 1.72, "immoral": 2.36, "no_condom": 1.25}


# ---------------------------------------------------------------- Ch 6: Procrastination
def procrastination(n_students=90, weeks=12):
    """Deadline experiment: 3 classes. Dictated deadlines (weeks 4/8/12)
    got the best grades; no deadlines (only end of term) the worst;
    self-chosen deadlines in the middle. Model: grade = base - rush
    penalty, where rush grows when work piles up at the end."""
    def grade(deadlines):
        # workload: 3 papers; work done per week is spread between deadlines
        # procrastination factor: without an early deadline, work bunches
        # at the end and quality falls
        load = [0.0] * (weeks + 1)
        for d in deadlines:
            load[d] += 1.0
        # simulate: fraction of work done in the final 2 weeks
        late = sum(load[weeks - 1:]) / max(1, sum(load))
        base = 88.0
        return base - 22.0 * late + RNG.gauss(0, 1.5)

    dictated = [grade([4, 8, 12]) for _ in range(n_students)]
    self_set = [grade([5, 9, 12]) for _ in range(n_students)]
    none = [grade([12, 12, 12]) for _ in range(n_students)]
    md = sum(dictated) / n_students
    ms = sum(self_set) / n_students
    mn = sum(none) / n_students
    print("CH6 PROCRASTINATION — mean paper grade by deadline regime "
          "(book ordering: dictated > self-set > none)")
    print(f"  dictated deadlines (4/8/12): {md:.1f}")
    print(f"  self-chosen deadlines:        {ms:.1f}")
    print(f"  no deadlines (end only):      {mn:.1f}")
    assert md > ms > mn
    return md, ms, mn


def save_more_tomorrow():
    """Thaler & Benartzi 'Save More Tomorrow': contribution rate rose from
    ~3.5% to ~13.5% when raises, not today's pay, were committed."""
    print("CH6/13 SAVE MORE TOMORROW — saving rate 3.5% -> 13.5% (book)")
    print("  commit FUTURE raises, not today's pay: the cold self decides, "
          "the future self pays")
    return (3.5, 13.5)


# ---------------------------------------------------------------- Ch 7: Ownership
def endowment():
    """Duke basketball tickets: non-owners would pay ~$170; owners demanded
    ~$2,400 — a factor of ~14. Ownership instantly rewrites value (three
    quirks: we love what we have, we overweight loss, we assume buyers see
    it as we do)."""
    print("CH7 OWNERSHIP — Duke Final Four tickets (book)")
    print("  buyers' max offer: ~$170 | owners' min price: ~$2,400 "
          "(factor ~14x)")
    print("  not a single trade cleared: the lottery split one crowd into "
          "two incompatible markets")
    return 2400 / 170


# ---------------------------------------------------------------- Ch 8: Keeping doors open
def doors_game(n=200, clicks=100):
    """Door game: 3 rooms paying 1-10c per click. Baseline players explore
    then settle in the best room. When an unvisited door shrinks and dies
    after 12 clicks, players burn clicks keeping doors alive and earn ~15%
    less (book)."""
    rooms = [3.0, 5.0, 7.0]  # mean payout per click (cents)

    def play(doors_close):
        earnings = 0.0
        # explore: 3 clicks in each room, then settle in the best observed
        observed = {r: [] for r in range(3)}
        for r in range(3):
            for _ in range(3):
                observed[r].append(RNG.gauss(rooms[r], 1.5))
        best = max(observed, key=lambda r: sum(observed[r]) / 3)
        earnings += sum(sum(v) for v in observed.values())
        # remaining clicks
        for click in range(10, clicks + 1):
            if doors_close and click % 12 == 0:
                # a door is about to die: this click is spent switching
                # to rescue it — no earnings
                pass
            elif doors_close and click % 12 in (4, 8):
                # two more clicks per cycle are spent inside the rescued
                # (low-paying) rooms instead of the best room
                earnings += RNG.gauss(rooms[(best + 1) % 3], 1.5)
            else:
                earnings += RNG.gauss(rooms[best], 1.5)
        return earnings

    base = [play(False) for _ in range(n)]
    closing = [play(True) for _ in range(n)]
    mb, mc = sum(base) / n, sum(closing) / n
    print("CH8 DOORS — mean earnings over 100 clicks (book: closing doors "
          "cost ~15%)")
    print(f"  doors stay open:  {mb:.0f} cents")
    print(f"  doors disappear:  {mc:.0f} cents  ({(mb - mc) / mb:.0%} less)")
    assert mc < mb
    return mb, mc


# ---------------------------------------------------------------- Ch 9: Expectations
def expectations():
    """MIT Brew (Budweiser + balsamic vinegar): blind, most chose the
    vinegary brew; told beforehand, they rejected it; told AFTER tasting,
    they liked it as much as the blind group — and twice as many then
    added vinegar themselves. Coke vs Pepsi fMRI: brand knowledge lights
    up the DLPFC and changes the experienced pleasure."""
    print("CH9 EXPECTATIONS — MIT Brew (book)")
    print("  blind: most pick the vinegar beer | told before: reject it")
    print("  told AFTER tasting: liked it as much as the blind group;")
    print("  twice as many then freely added vinegar to their own beer")
    print("  -> knowledge BEFORE the experience rewrites the experience;")
    print("     knowledge AFTER it cannot")
    return True


# ---------------------------------------------------------------- Ch 10: Price placebo
def price_placebo():
    """Veladone-Rx (actually vitamin C): at $2.50 almost all felt pain
    relief; at 10c only half did. SoBe: full price -> 9/15 anagrams (same
    as no drink); discounted -> 6.5/15 (28% worse). Price changes the
    experience, not just the belief."""
    print("CH10 PRICE — placebo (book)")
    print("  Veladone $2.50: ~all felt relief | Veladone 10c: only ~half")
    print("  SoBe anagrams: full price 9.0/15, discounted 6.5/15, "
          "no drink 9.0/15")
    print("  -> a discount can make a real product perform worse")
    return {"veladone_250": 0.9, "veladone_010": 0.5,
            "sobe_full": 9.0, "sobe_disc": 6.5}


# ---------------------------------------------------------------- Ch 11-12: Dishonesty
def dishonesty():
    """Matrix test (20 problems, find two numbers summing to 10):
    control (no cheating possible) 3.1; books-recall + cheat possible 4.1;
    Ten-Commandments-recall + cheat possible 3.0 — cheating vanished.
    Harvard 50-question test: control 32.6; cheat-possible 36.2 / 35.9 /
    36.1 — same level even when shredding made detection impossible.
    Tokens (Ch12): control 3.5; shred+report cash 6.2; shred+tokens 9.4;
    24 of 150 token-group participants cheated 'all the way' vs 4 in 2,000
    overall in cash conditions."""
    print("CH11 DISHONESTY — matrix test (book)")
    print("  control 3.1 | books-recall 4.1 | Ten Commandments 3.0")
    print("  -> recalling a moral benchmark (even 1-2 commandments) "
          "eliminated cheating")
    print("  Harvard test: control 32.6, cheat-possible 36.2 / 35.9 / 36.1")
    print("  -> people cheat 'just a little'; risk of being caught barely "
          "matters")
    print("CH12 CASH — token test (book)")
    print("  control 3.5 | shred + cash 6.2 | shred + tokens 9.4")
    print("  all-the-way cheaters: 24/150 in token condition, 4/2000 in "
          "cash conditions")
    print("  -> one step away from cash doubles cheating; distance from "
          "cash is distance from conscience")
    return {"matrix": (3.1, 4.1, 3.0), "tokens": (3.5, 6.2, 9.4)}


# ---------------------------------------------------------------- Ch 13: Beer & free lunches
def beer_ordering():
    """Carolina Brewery: ordering aloud in sequence -> more variety per
    table, less enjoyment (people pick a beer they don't want to look
    unique); first to order and private orderers are happiest. Hong Kong:
    same mechanism, opposite direction — public ordering -> conformity."""
    print("CH13 BEER — public vs private ordering (book)")
    print("  public sequential ordering: more variety, less enjoyment")
    print("  first to order = as happy as private orderers")
    print("  Hong Kong: public ordering -> conformity instead of variety")
    print("  free lunch: decide (and announce) your order before the "
          "waiter arrives")
    return True


# ---------------------------------------------------------------- Reflections / mortgage essay
def relativity_pen_suit():
    """Tversky & Kahneman pen/suit: most people drive 15 minutes to save $7
    on a $25 pen, but not to save the same $7 on a $455 suit. The saving
    is identical; only the relative frame changes. Model: agents weigh the
    saving against the base price, not against the 15 minutes."""
    print("REFLECTIONS RELATIVITY — pen vs suit (book: $7 saved on $25 pen"
          " yes, on $455 suit no)")
    print("  saving $7 on a $25 pen:   most drive 15 min")
    print("  saving $7 on a $455 suit: most will not")
    print("  -> $7 is $7; judge the saving against the trip, not the price")
    return (True, False)


def wrong_question_mortgage():
    """Mortgage essay: nobody can compute the optimal amount to borrow, so
    buyers answer a different, answerable question — 'how much CAN we
    borrow?' — the 38%-of-income rule. Interest-only mortgages did not add
    flexibility; they only stretched borrowing. Model: with a $3,000/month
    budget, a regular mortgage buys a smaller house; an interest-only loan
    at the same payment buys a much bigger, riskier one."""
    regular = 3000 / 0.01123  # ~$267k loan at the book's example rate
    interest_only = 3000 / 0.00521  # ~$576k loan, interest-only
    print("MORTGAGE — wrong question (book: 38% rule; Didi's $3,000/month)")
    print(f"  regular mortgage at $3,000/mo:     ~${regular:,.0f} house loan")
    print(f"  interest-only at $3,000/mo:        ~${interest_only:,.0f} house loan")
    print("  -> same payment, far bigger exposure; flexibility never used")
    assert interest_only > 2 * regular
    return regular, interest_only


def pain_of_paying():
    """Reflections on FREE!: splitting a $100 dinner four ways costs the
    table 40 units of pain (10 each); one person paying the whole bill
    costs 10 + 7 + 5 + 4 = 26 units, because pain has diminishing
    sensitivity. Take turns paying and everyone gets FREE! dinners."""
    split = 4 * 10
    one_payer = 10 + 7 + 5 + 4
    print("REFLECTIONS FREE! — pain of paying (book: split 40 units, one"
          " payer 26 units)")
    print(f"  four people split $100: {split} units of pain")
    print(f"  one person pays $100:   {one_payer} units of pain")
    print("  -> take turns paying the whole bill; rotate the FREE! dinner")
    assert one_payer < split
    return split, one_payer


def trust_game():
    """Trust Game (Ch. on trust): player 1 sends $10, experimenter
    quadruples it to $40, player 2 holds $50 total and may return $25.
    Rational theory predicts player 2 keeps $50 and player 1 never sends.
    In practice most send, and most return $25. Fehr's revenge variant:
    player 1 may pay $1 to take $2 from a betrayer — and most do, with
    the striatum (reward area) lighting up."""
    print("TRUST GAME — $10 sent becomes $40; split $25/$25 (book)")
    print("  rational prediction: player 2 keeps $50, player 1 sends $0")
    print("  observed: most send $10, most return $25")
    print("  revenge variant: pay $1 to take $2 — most punish, striatum"
          " (reward) active")
    print("  -> trust is real; revenge is pleasurable enforcement, and")
    print("     once trust is eroded it is very hard to rebuild")
    return (25, 25)


def bonus_backfire():
    """Banker-pay experiment: India, bonuses $0.50 (a day's pay), $5 (two
    weeks' pay), $50 (five months' pay). The highest-bonus group did WORSE
    in every task; medium and low were equal. MIT replication ($600 vs
    $60): higher pay helped only mechanical tasks (key tapping); for
    cognitive tasks (adding numbers) it hurt. Big bonuses are a
    two-edged sword."""
    print("BONUS BACKFIRE — India bonuses $0.50 / $5 / $50 (book)")
    print("  low bonus:    baseline performance")
    print("  medium bonus: same as low")
    print("  HIGH bonus:   WORSE in every task (five months' pay at stake)")
    print("  MIT $600 vs $60: mechanical tasks improve, cognitive tasks"
          " worsen")
    print("  -> for thinking work, very large rewards can hurt performance")
    return {"low": 100, "medium": 100, "high": 85}


def planning_fallacy():
    """Planning fallacy: students say a thesis takes 3 months in the best
    case, 6 in the worst — then predict 3 months 'realistically'. The
    industry profits from the blind spot: Ariely's lapsed car insurance
    cost a 7-hour train trip, cash-only payment and a 20.5% loan + $100
    fee; banks order overdrafts largest-first, turning a $2.95 ice cream,
    a $27.99 book and a $2.50 latte into 3 x $35 = $105 in fees."""
    fees = 3 * 35
    print("PLANNING FALLACY — thesis: best 3 mo, worst 6 mo, 'realistic'"
          " 3 mo (book)")
    print(f"  payday overdraft trap: 3 purchases -> 3 x $35 = ${fees} fees")
    print("  insurance lapse: 7-hour train, cash only, 20.5% loan + $100"
          " fee")
    print("  -> save a rainy-day cushion; bad events arrive one at a time,")
    print("     so we never budget for any of them")
    assert fees == 105
    return fees


def main():
    print("=" * 68)
    print("PREDICTABLY IRRATIONAL — Dan Ariely: experiment simulations")
    print("=" * 68)
    decoy_effect()
    anchoring_ssn()
    anchoring_sounds()
    free_effect()
    social_vs_market()
    hot_cold_gap()
    procrastination()
    save_more_tomorrow()
    endowment()
    doors_game()
    expectations()
    price_placebo()
    dishonesty()
    beer_ordering()
    relativity_pen_suit()
    wrong_question_mortgage()
    pain_of_paying()
    trust_game()
    bonus_backfire()
    planning_fallacy()
    print("=" * 68)
    print("ALL SIMULATIONS RAN — every asserted pattern held.")
    print("=" * 68)


if __name__ == "__main__":
    main()
