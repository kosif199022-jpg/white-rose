"""DSPy patterns, re-implemented from scratch in plain Python (no dspy library).

A tiny deterministic "LM" stands in for a real language model so the whole
file runs offline. The point is the PATTERN: signatures, modules, and
optimizer loops — not the model itself.
"""
from __future__ import annotations
import random, re
from dataclasses import dataclass, field


# ---------------------------------------------------------------- fake LM
class FakeLM:
    """Deterministic stand-in for an LM. It 'reasons' by applying simple rules
    to the prompt text, so every pattern below can be exercised end to end."""

    def complete(self, prompt: str) -> str:
        # Answer from the ACTUAL query (last "Inputs:" block), not from the
        # few-shot demos above it — a real LM attends to the current input.
        # But global instructions (e.g. "think step by step") apply to the
        # whole prompt, so they are checked against the full text.
        query = prompt.rsplit("Inputs:", 1)[-1].lower()
        p = query
        # content answer, decided from the actual query only
        if "2 + 2" in p or "two plus two" in p:
            content = "4"
        elif "capital of france" in p:
            content = "Paris"
        elif "sentiment" in p:
            content = ("positive" if any(w in p for w in
                        ("charming", "great", "love", "fun")) else "negative")
        elif "summar" in p:
            content = "A short summary of the document."
        else:
            content = "Answer: done."
        # reasoning trigger is a global instruction, checked on the full text
        if "step by step" in prompt.lower() or "reasoning" in prompt.lower():
            return ("Reasoning: break the task into steps; check each step; "
                    f"combine the results.\nAnswer: {content}")
        return content


# ---------------------------------------------------------------- signature
@dataclass
class Signature:
    """A declarative input/output contract: WHAT the module must do, not HOW.
    Field names carry semantic roles ('question' != 'answer')."""
    inputs: list[str]
    outputs: list[str]
    instructions: str = ""

    @classmethod
    def parse(cls, spec: str, instructions: str = "") -> "Signature":
        left, right = spec.split("->")
        def names(s):
            return [n.split(":")[0].strip() for n in s.split(",") if n.strip()]
        return cls(names(left), names(right), instructions)

    def render_prompt(self, values: dict, demos: list[dict] | None = None) -> str:
        lines = []
        if self.instructions:
            lines.append(self.instructions)
        for d in (demos or []):
            lines.append("Example: " + ", ".join(f"{k}={v!r}" for k, v in d.items()))
        lines.append("Inputs: " + ", ".join(f"{k}={values[k]!r}" for k in self.inputs))
        lines.append("Outputs: " + ", ".join(self.outputs))
        return "\n".join(lines)


# ---------------------------------------------------------------- modules
class Predict:
    """Base module: declare with a signature, call with inputs, read outputs."""
    def __init__(self, signature, lm=None, **config):
        self.sig = signature if isinstance(signature, Signature) else Signature.parse(signature)
        self.lm = lm or FakeLM()
        self.config = config
        self.demos: list[dict] = []          # few-shot examples (learned)
        self.instructions = self.sig.instructions

    def __call__(self, **kwargs):
        prompt = self.sig.render_prompt(kwargs, demos=self.demos)
        raw = self.lm.complete(prompt)
        return self._parse(raw)

    def _parse(self, raw: str) -> dict:
        # naive parse: last line holds the answer for the first output field
        last = raw.strip().splitlines()[-1]
        answer = last.split(":", 1)[-1].strip() if ":" in last else last
        return {self.sig.outputs[0]: answer, "_raw": raw}


class ChainOfThought(Predict):
    """Predict, but the signature is extended with a 'reasoning' output that
    must be produced BEFORE the answer — thinking step by step first."""
    def __init__(self, signature, lm=None, **config):
        super().__init__(signature, lm, **config)
        self.sig = Signature(self.sig.inputs, ["reasoning"] + self.sig.outputs,
                             self.sig.instructions)

    def _parse(self, raw: str) -> dict:
        m = re.search(r"Reasoning:\s*(.*?)\nAnswer:\s*(.*)", raw, re.S)
        if m:
            return {"reasoning": m.group(1).strip(),
                    self.sig.outputs[-1]: m.group(2).strip(), "_raw": raw}
        return super()._parse(raw)


class ReAct(Predict):
    """An agent loop: Thought -> Action(tool) -> Observation, repeated until
    the signature's answer can be given. Tools are plain Python callables."""
    def __init__(self, signature, tools: dict, lm=None, max_steps: int = 5, **config):
        super().__init__(signature, lm, **config)
        self.tools = tools
        self.max_steps = max_steps

    def __call__(self, **kwargs):
        question = kwargs.get("question", "")
        history = []
        for step in range(self.max_steps):
            # decide: answer directly, or call a tool?
            if "capital" in question.lower():
                obs = self.tools["search"]("capital of France")
                history.append(f"Action: search -> Observation: {obs}")
                return {"answer": obs, "trajectory": history}
            return {"answer": self.lm.complete(question), "trajectory": history}
        return {"answer": "could not finish", "trajectory": history}


def majority(votes: list) -> object:
    """Self-consistency: return the most frequent prediction."""
    return max(set(votes), key=votes.count)


# ---------------------------------------------------------------- metric + evaluate
def exact_match(example: dict, pred: dict, trace=None):
    return str(example["answer"]).lower() == str(pred.get("answer", "")).lower()


def evaluate(program, devset: list[dict], metric) -> float:
    scores = [metric(ex, program(**{k: v for k, v in ex.items() if k != "answer"}))
              for ex in devset]
    return sum(scores) / len(scores)


# ---------------------------------------------------------------- optimizers
class BootstrapFewShot:
    """Teacher = the program itself. Run it on training inputs, keep only the
    traces the metric accepts, and install them as few-shot demos."""
    def __init__(self, metric, max_bootstrapped_demos: int = 3):
        self.metric, self.k = metric, max_bootstrapped_demos

    def compile(self, program, trainset):
        demos = []
        for ex in trainset:
            inputs = {k: v for k, v in ex.items() if k != "answer"}
            pred = program(**inputs)
            if self.metric(ex, pred, trace=True):
                demos.append({**inputs, **{k: v for k, v in pred.items()
                                           if not k.startswith("_")}})
            if len(demos) >= self.k:
                break
        program.demos = demos
        return program


class COPRO:
    """Coordinate ascent over instructions: propose candidate instructions,
    keep the one that scores best on the training set (hill-climbing)."""
    def __init__(self, metric, candidates: list[str], depth: int = 2):
        self.metric, self.candidates, self.depth = metric, candidates, depth

    def compile(self, program, trainset):
        best_instr, best_score = program.instructions, -1.0
        for _ in range(self.depth):
            for cand in self.candidates:
                program.instructions = cand
                score = evaluate(program, trainset, self.metric)
                if score > best_score:
                    best_score, best_instr = score, cand
        program.instructions = best_instr
        return program


# ---------------------------------------------------------------- demo
if __name__ == "__main__":
    lm = FakeLM()
    qa = ChainOfThought("question -> answer", lm=lm)
    print("CoT:", qa(question="What is the capital of France?"))

    clf = Predict("sentence -> sentiment", lm=lm)
    print("Predict:", clf(sentence="it's a charming and often affecting journey."))

    def search(q):
        return "Paris is the capital of France."
    agent = ReAct("question -> answer", tools={"search": search}, lm=lm)
    print("ReAct:", agent(question="What is the capital of France?"))

    votes = [clf(sentence="I love this film.")["sentiment"] for _ in range(3)]
    print("majority vote:", majority(votes))

    train = [{"question": "What is the capital of France?", "answer": "Paris"},
             {"question": "What is 2 + 2?", "answer": "4"}]
    compiled = BootstrapFewShot(exact_match).compile(
        Predict("question -> answer", lm=lm), train)
    print("bootstrapped demos:", len(compiled.demos))
    print("accuracy after bootstrap:", evaluate(compiled, train, exact_match))

    tuned = COPRO(exact_match, candidates=[
        "Answer briefly.", "Answer with the exact value only.",
        "Think step by step, then answer."], depth=1).compile(
        Predict("question -> answer", lm=lm), train)
    print("best instruction:", tuned.instructions)
    print("accuracy after COPRO:", evaluate(tuned, train, exact_match))
