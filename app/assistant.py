"""A small, dependency-free rule-based assistant.

The assistant classifies an incoming message into an intent and produces a
reply. It intentionally avoids any external API calls so the application runs
fully offline with no secrets required.
"""

from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass

_POSITIVE_WORDS = {
    "good", "great", "awesome", "excellent", "happy", "love", "like",
    "wonderful", "fantastic", "nice", "amazing", "cool", "best",
}
_NEGATIVE_WORDS = {
    "bad", "terrible", "awful", "sad", "hate", "dislike", "horrible",
    "worst", "angry", "annoying", "broken", "buggy", "slow",
}

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.FloorDiv: operator.floordiv,
}
_ALLOWED_UNARYOPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


@dataclass
class Reply:
    """The result of handling a single user message."""

    intent: str
    reply: str


def _safe_eval(expression: str) -> float:
    """Evaluate a simple arithmetic expression safely.

    Only numbers and the basic arithmetic operators are permitted; anything
    else (names, calls, attribute access) raises ``ValueError``.
    """

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, int | float):
                raise ValueError("only numeric constants are allowed")
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            return _ALLOWED_BINOPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
            return _ALLOWED_UNARYOPS[type(node.op)](_eval(node.operand))
        raise ValueError("unsupported expression")

    tree = ast.parse(expression, mode="eval")
    return _eval(tree)


def _sentiment(text: str) -> str:
    words = re.findall(r"[a-z']+", text.lower())
    score = sum(w in _POSITIVE_WORDS for w in words) - sum(
        w in _NEGATIVE_WORDS for w in words
    )
    if score > 0:
        return "positive"
    if score < 0:
        return "negative"
    return "neutral"


class Assistant:
    """Classifies a message into an intent and produces a reply."""

    HELP_TEXT = (
        "I'm a tiny rule-based assistant. Try:\n"
        "  • 'hello' — say hi\n"
        "  • 'calc 2 * (3 + 4)' — evaluate arithmetic\n"
        "  • 'reverse hello world' — reverse text\n"
        "  • 'count some words here' — count words\n"
        "  • 'sentiment I love this' — analyze sentiment\n"
        "  • anything else — I'll echo it back"
    )

    def handle(self, message: str) -> Reply:
        text = (message or "").strip()
        if not text:
            return Reply(intent="empty", reply="Say something and I'll respond!")

        lowered = text.lower()

        if re.fullmatch(r"(hi|hello|hey|yo|howdy)[!.]*", lowered):
            return Reply(intent="greeting", reply="Hello! How can I help you today?")

        if lowered in {"help", "?"} or lowered.startswith("help "):
            return Reply(intent="help", reply=self.HELP_TEXT)

        calc_match = re.match(r"(?:calc|calculate|compute|math)\s+(.+)", lowered)
        if calc_match or re.fullmatch(r"[\d\s+\-*/%().^]+", text):
            expression = calc_match.group(1) if calc_match else text
            expression = expression.replace("^", "**")
            try:
                result = _safe_eval(expression)
            except (ValueError, SyntaxError, ZeroDivisionError, TypeError):
                return Reply(
                    intent="calc",
                    reply="I couldn't evaluate that expression. Try 'calc 2 * (3 + 4)'.",
                )
            if result.is_integer():
                pretty = str(int(result))
            else:
                pretty = str(round(result, 6))
            return Reply(intent="calc", reply=f"= {pretty}")

        reverse_match = re.match(r"reverse\s+(.+)", text, flags=re.IGNORECASE)
        if reverse_match:
            return Reply(intent="reverse", reply=reverse_match.group(1)[::-1])

        count_match = re.match(r"count\s+(.+)", text, flags=re.IGNORECASE)
        if count_match:
            n = len(count_match.group(1).split())
            noun = "word" if n == 1 else "words"
            return Reply(intent="count", reply=f"That's {n} {noun}.")

        sentiment_match = re.match(r"sentiment\s+(.+)", text, flags=re.IGNORECASE)
        if sentiment_match:
            label = _sentiment(sentiment_match.group(1))
            return Reply(intent="sentiment", reply=f"Sentiment: {label}.")

        return Reply(intent="echo", reply=f"You said: {text}")


assistant = Assistant()
