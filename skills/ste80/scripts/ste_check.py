#!/usr/bin/env python3
"""ste_check: a small heuristic linter for AI tells and STE-style (ASD-STE100-inspired) English.

Part of the ste80 skill (forked from Dodaios/ste80-humanizer). It finds places to look at.
It does not prove compliance with ASD-STE100 and it is not an AI detector.
No dependencies. Python 3.8+.

Usage:
    python3 ste_check.py FILE [FILE ...]
    python3 ste_check.py --strict FILE
    python3 ste_check.py --ignore passive,word FILE
    python3 ste_check.py --select not-x-but-y,chatbot FILE
    python3 ste_check.py --max-findings 5 FILE
    python3 ste_check.py --list-rules
    python3 ste_check.py --compare ORIGINAL REWRITE
    cat draft.txt | python3 ste_check.py -
    python3 ste_check.py --json FILE

What it skips: YAML front matter, fenced and 4-space indented code, Markdown
tables, inline code, URLs and text in double quotes. Headings are checked as
their own unit and may use "-ing" forms. An unclosed ``` fence gives an
'unclosed-fence' finding, because everything after it goes unchecked.

Inline suppression comments (ignored inside code blocks and inline code):
    <!-- ste-check-disable -->
    <!-- ste-check-disable passive word -->
    <!-- ste-check-enable -->
    <!-- ste-check-enable passive -->
    <!-- ste-check-disable-next-line passive -->

An unknown rule name in a comment gives a 'directive' finding.

--compare lists numbers, code, CLI flags, URLs, quotes and hedges that are in
ORIGINAL but not in REWRITE (fidelity-* rules). It does not check meaning.

Exit code: 0 if findings <= --max-findings (default 0), 1 if more, 2 on usage error.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
import re
import sys
from dataclasses import dataclass, asdict

# --- Word lists (short, paraphrased working lists; not the ASD dictionary) ---

SWAPS = {
    "utilize": "use", "utilise": "use", "leverage": "use", "employ": "use",
    "perform": "do", "conduct": "do", "accomplish": "do", "facilitate": "help, let",
    "verify": "make sure", "commence": "start",
    "initiate": "start", "terminate": "stop", "eliminate": "remove",
    "modify": "change", "indicate": "show", "demonstrate": "show",
    "obtain": "get", "acquire": "get", "assist": "help",
    "attempt": "try", "retain": "keep", "observe": "monitor, see",
    "locate": "find", "determine": "find", "subsequently": "then",
    "therefore": "thus, as a result", "hence": "thus",
    "furthermore": "also", "moreover": "also", "additionally": "also",
    "whereas": "but",
    "numerous": "many", "adequate": "sufficient", "identical": "same",
    "simultaneously": "at the same time", "prior to": "before",
    "due to": "because of", "in order to": "to", "in the event that": "if",
    "it is important to note": "(delete)", "it's important to note": "(delete)",
    "it should be noted": "(delete)",
    "delve": "examine", "robust": "strong, reliable", "seamless": "(delete)",
    "seamlessly": "(delete)", "comprehensive": "full", "crucial": "important",
    "pivotal": "important", "landscape": "field, area", "realm": "field, area",
    "showcase": "show", "streamline": "simplify", "empower": "let, help",
    "harness": "use", "foster": "help", "underscore": "show",
    "game-changer": "(delete)", "tapestry": "(delete)", "testament": "(delete) or say what it shows",
    "elevate": "improve", "unlock": "let, give", "intricate": "complex", "meticulous": "careful",
    "vibrant": "(delete)", "enhance": "improve", "groundbreaking": "(fact or delete)",
    "cutting-edge": "(fact or delete)", "world-class": "(fact or delete)", "best-in-class": "(fact or delete)",
    "renowned": "(fact or delete)", "stunning": "(delete)", "breathtaking": "(delete)",
    "serves as": "is", "stands as": "is", "boasts": "has",
}

# Words that are fine in 80% prose but not in strict STE style.
STRICT_ONLY_SWAPS = {
    "however": "but", "via": "through", "whether": "if", "provide": "give",
    "ensure": "make sure",
    "need": "necessary (adj)", "may": "can", "might": "can",
    "could": "can (keep 'could' only as the past of 'can')",
    "should": "must", "shall": "must", "would": "will", "since": "because",
    "both": "the two", "further": "more", "additional": "more",
    "acceptable": "permitted", "portion": "part",
    "required": "necessary", "insert": "put", "rotate": "turn",
    "avoid": "prevent", "inspect": "examine",
    "e.g.": "for example", "i.e.": "that is", "etc.": "and other",
}

TELLS = [
    (r"\b(?:it'?s|it is|this is|that'?s|is)\s+not\s+(?:just|only|merely|simply|about)\b", "not-x-but-y", "'not just X, but Y' framing: state the point"),
    (r"\bnot\s+(?:just|only|merely)\b[^.]{0,80}\bbut\b", "not-x-but-y", "'not just X but Y' framing: state the point"),
    (r"\b(?:isn'?t|aren'?t|wasn'?t)\s+(?:just|only|merely|simply|about)\b", "not-x-but-y", "'this isn't just X' framing: state the point"),
    (r"\bit'?s not (?:a|an|the)\b[^.]{0,60},\s*it'?s\b", "not-x-but-y", "'it's not X, it's Y' framing: state the point"),
    (r"^(?:great question|certainly|of course|sure|absolutely)[!,.]", "chatbot", "chatbot opener: delete"),
    (r"\bi hope this helps\b|\blet me know (?:if|what|how|whether)\b|\bwould you like me to\b|\bfeel free to\b|\bhappy to help\b", "chatbot", "chatbot closer: delete"),
    (r"\blet'?s (?:dive|delve|break (?:this|it) down|explore|unpack)\b|\bhere'?s the thing\b|\bwithout further ado\b", "run-up", "run-up before the point: start with the point"),
    (r"\bat its core\b|\bthe real question is\b|\bfundamentally\b|\bat the end of the day\b", "fake-depth", "fake depth: say the plain claim"),
    (r"\blet that sink in\b|\band that changes everything\b|\bthat'?s the real (?:win|story)\b|\bread that again\b", "closer", "dramatic closer: delete"),
    (r"\bdon'?t get me wrong\b|\bto be clear\b|\bone might be tempted\b", "strawman", "arguing with nobody: remove"),
    (r"\bas of my (?:last|latest) (?:update|training)\b|\bbased on (?:the )?available information\b", "knowledge-hedge", "knowledge-limit hedge: delete"),
    (r"\bin this (?:guide|article|section|post),? (?:we|i)(?:'ll| will)\b", "meta", "writing about the text: give the content"),
    (r"\b(?:could|may|might) (?:potentially|possibly|arguably)\b", "stacked-hedge", "stacked hedge: keep one hedge"),
    (r"\b(?:experts|studies|many people|observers) (?:say|agree|show|believe|suggest)\b", "vague-authority", "vague authority: name the source or delete"),
    (r"(?:,\s+|\band\s+)(?:highlighting|underscoring|emphasizing|ensuring|reflecting|showcasing|fostering|cultivating|contributing to)\b", "ing-rider", "shallow '-ing' rider: delete or make it a sentence"),
    (r"\b(?:plays|play|played) a (?:pivotal|crucial|key|vital) role\b|\bmarks? a (?:significant|major) milestone\b|\bthe future looks bright\b", "inflation", "inflated significance: say what happened"),
    (r"\b(?:is|are|was|were) associated with\b|\b(?:in connection with|linked to(?! from)|tied to)\b", "vague-association", "vague connection: name the relation (founded, caused, part of)"),
    (r"\b(?:is|are|was|were|be)(?:\s+\w+ly)?\s+(?:high-quality|well-known|well-documented|long-term|real-time|well-tested|client-facing)\b", "hyphen-pair", "drop the hyphen after the noun ('is well documented')"),
    (r"^(?:that'?s|this is) (?:the real|why it|what) ", "closer", "possible one-line closer: cut it if it repeats the point"),
]

BUILTIN_RULES = frozenset({
    "contraction",
    "curly-quotes",
    "dash",
    "directive",
    "ing-form",
    "modal-passive",
    "noun-only",
    "paragraph-length",
    "passive",
    "perfect-tense",
    "phrasal-verb",
    "progressive",
    "semicolon",
    "sentence-length",
    "unclosed-fence",
    "word",
})

FIDELITY_RULES = frozenset({
    "fidelity-certainty",
    "fidelity-code",
    "fidelity-number",
    "fidelity-quote",
    "fidelity-url",
})

ALL_RULES = frozenset(BUILTIN_RULES | FIDELITY_RULES | {rule for _, rule, _ in TELLS})

DIRECTIVE_RE = re.compile(
    r"<!--\s*ste-check-(disable-next-line|disable|enable)(?:\s+([^>]*?))?\s*-->",
    re.I,
)

PHRASAL = [
    "set up", "find out", "look into", "look at", "fill in", "fill out",
    "turn on", "turn off", "switch on", "switch off", "go through",
    "point out", "put together", "take out", "come up with", "give up",
    "carry out", "figure out", "check out", "back up", "shut down",
]

ING_NOUN_OK = {
    "during", "following", "opening", "remaining", "according", "something",
    "nothing", "anything", "everything", "thing", "things", "string", "strings",
    "bring", "ring", "spring", "king", "wing", "sing", "single", "logging",
    "caching", "routing", "testing", "debugging", "networking", "staging",
    "setting", "settings", "mapping", "warning", "warnings", "building",
    "meaning", "morning", "evening", "ceiling", "padding", "spacing",
    "rendering", "hosting", "tooling", "training", "pricing", "billing",
    "encoding", "streaming", "scheduling", "parsing", "linting", "formatting",
    "being", "missing", "existing", "incoming", "outgoing", "pending",
}

NOT_PARTICIPLE = {
    "different", "present", "absent", "current", "recent", "frequent", "silent",
    "independent", "efficient", "sufficient", "apparent", "consistent", "important",
    "relevant", "urgent", "evident", "excellent", "competent", "dependent", "transparent",
    "open", "even", "often", "golden", "hidden", "sudden", "wooden", "own", "down",
    "shown", "known", "unknown", "brown", "grown", "drawn", "built", "content",
    "intent", "event", "agent", "client", "point", "front", "want", "difficult",
}

# "-ing" words that read as adjectives after "is": "the result is interesting" is not progressive.
ING_ADJECTIVE = {
    "interesting", "amazing", "exciting", "confusing", "misleading", "surprising", "boring",
    "annoying", "challenging", "demanding", "promising", "encouraging", "frustrating",
    "disappointing", "overwhelming", "convincing", "compelling", "appealing", "alarming",
    "worrying", "striking", "outstanding", "rewarding", "tempting", "refreshing", "satisfying",
    "fascinating", "intriguing", "inviting", "shocking", "thrilling", "willing", "lacking",
    "loving", "caring", "embarrassing", "depressing", "relaxing", "terrifying", "puzzling",
}

# Irregular past participles. "known", "shown", "built" and "hidden" stay out on purpose (see NOT_PARTICIPLE).
IRREGULAR_PARTICIPLES = {
    "written", "rewritten", "taken", "given", "forgiven", "broken", "chosen", "done", "undone",
    "made", "sent", "kept", "swept", "found", "held", "upheld", "lost", "left", "paid", "told",
    "sold", "bought", "brought", "caught", "taught", "thought", "sought", "spent", "meant",
    "dealt", "begun", "driven", "eaten", "fallen", "forgotten", "frozen", "gotten", "ridden",
    "risen", "shaken", "spoken", "stolen", "sworn", "torn", "worn", "beaten", "bitten", "bound",
    "hung", "strung", "led", "fed", "met", "shut", "split", "spread", "struck", "stuck", "run",
    "set", "put", "cut", "seen", "overridden", "withdrawn", "understood", "won", "slid", "lit",
    "woven", "proven", "thrown", "blown", "flown", "sewn", "mistaken", "forbidden",
}
# Prefixed forms of these also count: overwritten, undertaken, overthrown.
PARTICIPLE_ENDINGS = tuple(w for w in IRREGULAR_PARTICIPLES if len(w) >= 5 and w.endswith(("en", "wn")))

# Words that end in "-ed" but are not participles.
ED_NOT_PARTICIPLE = {
    "indeed", "shed", "hundred", "kindred", "naked", "wicked", "sacred", "rugged", "ragged",
    "crooked", "beloved", "embed", "sled", "biased",
}


def is_participle(word: str) -> bool:
    w = word.lower()
    if w in NOT_PARTICIPLE or w in ED_NOT_PARTICIPLE:
        return False
    if w in IRREGULAR_PARTICIPLES or w.endswith(PARTICIPLE_ENDINGS):
        return True
    if not w.endswith("ed") or len(w) < 4:  # "red", "bed"
        return False
    return not w.endswith("eed") or w in {"freed", "agreed", "guaranteed"}  # "need", "speed"


AUX = r"(?:am|is|are|was|were|be|been|being)"
PASSIVE_RE = re.compile(rf"\b{AUX}\s+(?:not\s+)?(?:\w+ly\s+)?([a-z]+)\b", re.I)
PERFECT_RE = re.compile(r"\b(?:has|have|had)\s+(?:not\s+|never\s+|already\s+|just\s+|\w+ly\s+)?([a-z]+)\b", re.I)
PROGRESSIVE_RE = re.compile(rf"\b{AUX}\s+(?:not\s+)?(\w+ing)\b", re.I)
MODAL_PASSIVE_RE = re.compile(r"\b(?:can|could|may|might|must|should|shall|will|would)\s+(?:not\s+)?be\s+(?:\w+ly\s+)?([a-z]+)\b", re.I)
CONTRACTION_RE = re.compile(r"\b\w+(?:n't|'re|'ve|'ll|'d|'m)\b|\b(?:it|that|there|what|here|let)'s\b", re.I)
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*|\d[\w.,:/%-]*")
QUOTED_PROSE_RE = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”")


def _swap_re(word: str) -> re.Pattern:
    """Match a swap word and its inflected forms: leverage(s|d), utiliz(ing), modif(ies)."""
    if not word.isalpha():  # phrases, "e.g.", "game-changer"
        forms = re.escape(word)
    elif word == "may":  # the modal, not the month in "May 2024"
        forms = r"may(?!\s+\d)"
    elif word.endswith("e"):
        forms = rf"{word[:-1]}(?:e|es|ed|ing)"
    elif word.endswith("y") and word[-2] not in "aeiou":
        forms = rf"{word[:-1]}(?:y|ies|ied|ying)"
    else:
        forms = rf"{word}(?:s|es|ed|ing)?"
    return re.compile(rf"(?<![\w-]){forms}(?![\w-])")


SWAP_RES = {word: _swap_re(word) for word in SWAPS}
STRICT_SWAP_RES = {word: _swap_re(word) for word in STRICT_ONLY_SWAPS}

INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
BARE_URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
# A number with an optional unit or suffix: 40+, 99.9%, 4.0.0, v2, 30s, 100ms, 8GB, 2x, 300 seconds.
UNIT_WORDS = r"(?:milliseconds?|ms|seconds?|secs?|s|minutes?|mins?|hours?|hrs?|h|days?|weeks?|months?|years?|kb|mb|gb|tb|px|percent)"
NUMBER_TOKEN_RE = re.compile(
    rf"(?<![A-Za-z0-9_])v?\d+(?:[.,]\d+)*(?:\+|%|[A-Za-z]{{1,5}}|\s+{UNIT_WORDS}(?![A-Za-z0-9_]))?(?![A-Za-z0-9_])",
    re.I,
)
UNIT_ALIASES = {
    "millisecond": "ms", "milliseconds": "ms", "second": "s", "seconds": "s", "sec": "s", "secs": "s",
    "minute": "min", "minutes": "min", "mins": "min", "hour": "h", "hours": "h", "hr": "h", "hrs": "h",
    "days": "day", "weeks": "week", "months": "month", "years": "year", "percent": "%",
}
CLI_FLAG_RE = re.compile(r"(?<![\w-])--[A-Za-z][\w-]*")
QUOTE_SPAN_RE = re.compile(r"\"([^\"\n]{4,})\"|“([^”\n]{4,})”")

# Qualifier families for --compare. Each qualifier in the original needs its own counterpart in
# the rewrite, counted, so one surviving "can" does not cover a dropped "in most cases".
# (name, pattern in the original, patterns that keep it in the rewrite)
HEDGE_FAMILIES = [
    ("may need to", (r"(?:may|might) (?:need|have) to",),
     (r"(?:may|might|could) (?:need|have) to", r"if (?:needed|necessary)", r"when needed")),
    ("in most cases", (r"in most cases",),
     (r"in most cases", r"in many cases", r"most of the time", r"usually", r"typically", r"generally", r"mostly")),
    ("up to", (r"up to(?=\s+[$~]?\d)",), (r"up to", r"at most", r"as much as", r"a maximum of")),
    ("typically", (r"typically", r"usually", r"generally", r"normally"),
     (r"typically", r"usually", r"generally", r"normally", r"in most cases", r"often")),
    ("often", (r"often", r"frequently"), (r"often", r"frequently", r"usually", r"typically")),
    ("approximately", (r"approximately", r"roughly"), (r"approximately", r"roughly", r"about", r"around")),
    ("probably", (r"probably", r"likely", r"possibly", r"perhaps"),
     (r"probably", r"likely", r"possibly", r"perhaps", r"may", r"might", r"could", r"can")),
    ("sometimes", (r"sometimes", r"occasionally"),
     (r"sometimes", r"occasionally", r"in some cases", r"can", r"may", r"might")),
    ("may", (r"may", r"might", r"could", r"tends? to"),
     (r"may", r"might", r"could", r"can", r"possibly", r"perhaps", r"probably", r"likely", r"tends? to")),
]
_ALL_HEDGE_ALTS = sorted({alt for _, src, keep in HEDGE_FAMILIES for alt in src + keep}, key=len, reverse=True)
HEDGE_TOKEN_RE = re.compile(r"\b(?:" + "|".join(_ALL_HEDGE_ALTS) + r")\b", re.I)


@dataclass
class Finding:
    line: int
    rule: str
    message: str
    excerpt: str


def _parse_directive_rules(raw: str | None) -> set[str]:
    if not raw or not raw.strip():
        return set()
    return {tok.strip().lower() for tok in re.split(r"[\s,]+", raw.strip()) if tok.strip()}


def classify_lines(text: str) -> tuple[list[tuple[int, str, str]], int]:
    """Return ([(line_no, line, kind)], unclosed_fence_line or 0).

    kind is one of: front, fence, code, indented, table, heading, prose.
    The one parser for front matter and code; every other function reads its result.
    """
    out: list[tuple[int, str, str]] = []
    in_front = in_code = False
    fence_line = 0
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if i == 1 and line.strip() == "---":
            in_front = True
            out.append((i, line, "front"))
            continue
        if in_front:
            in_front = line.strip() != "---"
            out.append((i, line, "front"))
            continue
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            fence_line = i if in_code else 0
            out.append((i, line, "fence"))
            continue
        if in_code:
            kind = "code"
        elif line.startswith(("    ", "\t")):
            kind = "indented"
        elif line.lstrip().startswith("|"):
            kind = "table"
        elif re.match(r"^\s{0,3}#{1,6}\s", line):
            kind = "heading"
        else:
            kind = "prose"
        out.append((i, line, kind))
    return out, fence_line


def parse_suppressions(text: str) -> tuple[dict[int, set[str] | None], list[tuple[int, str]]]:
    """Return ({line_no: None (all rules) or set[str] (named rules)}, [(line_no, unknown_rule)]).

    Directives inside YAML front matter, fenced code blocks, indented code blocks,
    or inline backtick spans are ignored.
    """
    suppressed: dict[int, set[str] | None] = {}
    unknown: list[tuple[int, str]] = []
    block_all = False
    block_rules: set[str] = set()
    next_line_all = False
    next_line_rules: set[str] = set()

    for i, line, kind in classify_lines(text)[0]:
        if kind == "front":
            continue
        if kind in ("fence", "code", "indented"):
            next_line_all = False
            next_line_rules.clear()
            continue

        # Capture any pending next-line suppression for this line before updating it.
        cur_next_all = next_line_all
        cur_next_rules = set(next_line_rules)
        next_line_all = False
        next_line_rules.clear()

        # Ignore directives written inside inline code spans.
        scannable = re.sub(r"`[^`]*`", "", line)
        for m in DIRECTIVE_RE.finditer(scannable):
            action = m.group(1).lower()
            rules = _parse_directive_rules(m.group(2))
            unknown.extend((i, name) for name in sorted(rules - ALL_RULES))
            if action == "disable":
                if not rules:
                    block_all = True
                else:
                    block_rules.update(rules)
            elif action == "enable":
                if not rules:
                    block_all = False
                    block_rules.clear()
                else:
                    if block_all:
                        block_all = False
                        block_rules = set(ALL_RULES) - rules
                    else:
                        block_rules.difference_update(rules)
            elif action == "disable-next-line":
                if not rules:
                    next_line_all = True
                else:
                    next_line_rules.update(rules)

        if block_all or cur_next_all:
            suppressed[i] = None
        else:
            combined = block_rules | cur_next_rules
            if combined:
                suppressed[i] = set(combined)

    return suppressed, unknown


def _is_suppressed(suppressions: dict[int, set[str] | None], line_no: int, rule: str) -> bool:
    if line_no not in suppressions:
        return False
    entry = suppressions[line_no]
    return entry is None or rule in entry


def strip_markdown(text: str) -> list[tuple[int, str]]:
    """Return (line_no, line) for prose lines. Drop code blocks, tables, front matter.

    A blank entry ends a paragraph. A heading is a paragraph of its own.
    Quoted text becomes one word, QUOTE, so no rule lints inside a quote.
    """
    out = []
    for i, line, kind in classify_lines(text)[0]:
        if kind == "front":
            continue
        if kind in ("fence", "code", "indented", "table"):
            out.append((i, ""))
            continue
        line = line.replace("’", "'").replace("‘", "'")  # curly apostrophes
        line = re.sub(r"`[^`]*`", "CODE", line)            # inline code = 1 word
        line = DIRECTIVE_RE.sub("", line)                  # inline ste-check directives
        line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)  # links
        line = re.sub(r"https?://\S+", "URL", line)
        line = QUOTED_PROSE_RE.sub("QUOTE", line)          # quotes = 1 word, never linted
        if kind == "heading":
            out.append((i, ""))
            out.append((i, re.sub(r"^\s*#+\s+", "", line)))
            out.append((i, ""))
            continue
        if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", line):
            out.append((i, ""))                               # each list item = own paragraph
            line = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line)
        line = re.sub(r"^\s*>\s?", "", line)                   # quotes
        line = re.sub(r"\*\*|__|\*|_", "", line)
        out.append((i, line))
    return out


def paragraphs(lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    paras, buf, start = [], [], None
    for no, line in lines:
        if line.strip():
            if start is None:
                start = no
            buf.append(line.strip())
        elif buf:
            paras.append((start, " ".join(buf)))
            buf, start = [], None
    if buf:
        paras.append((start, " ".join(buf)))
    return paras


ABBREV_RE = re.compile(
    r"\b(?:e\.g|i\.e|a\.m|p\.m|U\.S|U\.K|etc|vs|approx|Dr|Mr|Mrs|Ms|No|Fig|Figs|Inc|Ltd"
    r"|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\."
)


def sentences(paragraph: str) -> list[str]:
    protected = ABBREV_RE.sub(lambda m: m.group(0).replace(".", "§"), paragraph)
    parts = re.split(r"(?<=[.!?:])\s+(?=[A-Z0-9\"'(])", protected)
    return [p.replace("§", ".").strip() for p in parts if p.strip()]


def count_words(sentence: str) -> int:
    """STE word count: parentheses, quotes, a number with its unit, "e.g.", "./run.sh" and "Ctrl+C" are one word each."""
    s = re.sub(r"\([^)]*\)", " PAREN ", sentence)         # parentheses = 1 word
    s = re.sub(r"\"[^\"]*\"|“[^”]*”", " QUOTE ", s)        # quoted text = 1 word
    s = re.sub(rf"\b(\d[\d.,]*)\s*(?:%|{UNIT_WORDS})\b", r"\1", s, flags=re.I)
    return sum(1 for tok in s.split() if re.search(r"[A-Za-z0-9]", tok))


IMPERATIVE_VERBS = {
    "abort", "add", "announce", "apply", "ask", "attach", "avoid", "call", "change", "check",
    "choose", "clean", "clear", "click", "close", "configure", "confirm", "connect", "copy",
    "create", "decrease", "delete", "deploy", "disable", "disconnect", "do", "download", "drain",
    "edit", "enable", "enter", "ensure", "examine", "find", "flush", "get", "give", "increase",
    "inspect", "install", "keep", "kill", "let", "limit", "log", "make", "measure", "merge",
    "monitor", "move", "note", "notify", "open", "pause", "post", "prepare", "press", "publish",
    "pull", "push", "put", "read", "reboot", "record", "reduce", "remove", "rename", "replace",
    "rerun", "restart", "restore", "retry", "revert", "review", "revoke", "roll", "rotate", "run",
    "save", "schedule", "select", "send", "set", "sign", "skip", "specify", "start", "stop",
    "store", "submit", "switch", "tag", "take", "tell", "test", "try", "turn", "type", "update",
    "upgrade", "upload", "use", "validate", "verify", "wait", "watch", "write",
}
CONDITION_WORDS = {"if", "when", "before", "after", "once", "unless", "while", "until", "to"}


def is_imperative(sentence: str) -> bool:
    """True for an instruction. A leading condition ("If X, ...") is judged by the clause after its comma."""
    words = WORD_RE.findall(sentence)
    first = words[0].lower() if words else ""
    if first in CONDITION_WORDS:
        return "," in sentence and is_imperative(sentence.split(",", 1)[1])
    return first in IMPERATIVE_VERBS


def _scan_blocks(text: str) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """Return (prose_lines, fenced_blocks) for --compare.

    Indented lines count as prose here: the same rule applies to both texts, and a list
    nested by four spaces in the rewrite must not hide its numbers.
    """
    prose: list[tuple[int, str]] = []
    fenced: list[tuple[int, str]] = []
    fence_start = 0
    fence_buf: list[str] = []
    for i, line, kind in classify_lines(text)[0]:
        if kind == "front":
            continue
        if kind == "fence":
            if not fence_start:
                fence_start, fence_buf = i, []
            else:
                fenced.append((fence_start, "\n".join(fence_buf).strip()))
                fence_start = 0
        elif kind == "code":
            fence_buf.append(line)
        else:
            prose.append((i, line))
    if fence_start and fence_buf:
        fenced.append((fence_start, "\n".join(fence_buf).strip()))
    return prose, fenced


def _number_key(token: str) -> str:
    """'300 seconds' and '300s' -> '300s'; '300 ms' -> '300ms'."""
    m = re.match(r"(v?\d+(?:[.,]\d+)*)\s*(.*)", token.lower())
    num, unit = m.group(1), m.group(2)
    return num + UNIT_ALIASES.get(unit, unit)


def _hedge_family(text: str, start: int, end: int) -> str | None:
    """The qualifier family of the token at text[start:end], or None if it is not a qualifier there."""
    for name, src, _ in HEDGE_FAMILIES:
        for alt in src:
            m = re.compile(alt, re.I).match(text, start)
            if m and m.end() == end:
                return name
    return None


def _extract_fidelity_items(text: str) -> dict:
    """Extract factual anchors (code, URLs, numbers, quotes, hedges) with line numbers."""
    prose, fenced = _scan_blocks(text)
    inline_code: list[tuple[int, str, str]] = []
    urls: list[tuple[int, str, str]] = []
    numbers: list[tuple[int, str, str]] = []
    quotes: list[tuple[int, str, str]] = []
    hedges: list[tuple[int, str, str, str | None]] = []

    for no, raw_line in prose:
        excerpt = raw_line.strip()[:100]
        for m in INLINE_CODE_RE.finditer(raw_line):
            inline_code.append((no, m.group(1), excerpt))

        no_code = INLINE_CODE_RE.sub(" ", raw_line)
        for m in CLI_FLAG_RE.finditer(no_code):
            inline_code.append((no, m.group(0), excerpt))
        no_code = CLI_FLAG_RE.sub(" ", no_code)

        for m in MD_LINK_RE.finditer(no_code):
            target = m.group(1).strip()
            if target:
                urls.append((no, target, excerpt))
        no_links = MD_LINK_RE.sub(" ", no_code)
        for m in BARE_URL_RE.finditer(no_links):
            target = m.group(0).rstrip(".,;:!?")
            if target:
                urls.append((no, target, excerpt))
        clean = BARE_URL_RE.sub(" ", no_links)

        for m in QUOTE_SPAN_RE.finditer(clean):
            q = (m.group(1) or m.group(2) or "").strip()
            if q:
                quotes.append((no, q, excerpt))

        # Strip leading Markdown list numbering ("1. ", "2) ") so re-formatting lists does not false-positive.
        num_line = re.sub(r"^\s*(?:>\s*)*(?:\d+[.)])\s+", "", clean)
        for m in NUMBER_TOKEN_RE.finditer(num_line):
            numbers.append((no, _number_key(m.group(0)), excerpt))

        for m in HEDGE_TOKEN_RE.finditer(clean):
            tok = " ".join(m.group(0).lower().split())
            hedges.append((no, tok, excerpt, _hedge_family(clean, m.start(), m.end())))

    return {
        "fenced": fenced,
        "inline_code": inline_code,
        "urls": urls,
        "numbers": numbers,
        "quotes": quotes,
        "hedges": hedges,
    }


def compare_texts(original: str, rewrite: str) -> list[Finding]:
    """Compare original and rewritten text for dropped code, URLs, numbers, quotes, or uncertainty."""
    orig = _extract_fidelity_items(original)
    rew = _extract_fidelity_items(rewrite)
    findings: list[Finding] = []

    # 1 and 2. Code. Inline code moved into a fenced block (or the reverse) still counts as kept.
    def norm_block(block: str) -> str:
        return "\n".join(line.strip() for line in block.splitlines()).strip()

    rew_fenced = Counter(norm_block(block) for _, block in rew["fenced"] if block)
    rew_fenced_text = "\n".join(rew_fenced)
    rew_inline = Counter(tok for _, tok, _ in rew["inline_code"])
    for line, block in orig["fenced"]:
        key = norm_block(block)
        if not key:
            continue
        if rew_fenced[key] > 0:
            rew_fenced[key] -= 1
        elif "\n" not in key and rew_inline[key] > 0:
            rew_inline[key] -= 1
        else:
            first_line = block.splitlines()[0][:80]
            findings.append(
                Finding(line, "fidelity-code", "fenced code block from original missing or altered in rewrite", first_line)
            )

    for line, tok, excerpt in orig["inline_code"]:
        if rew_inline[tok] > 0:
            rew_inline[tok] -= 1
        elif tok not in rew_fenced_text:
            findings.append(
                Finding(line, "fidelity-code", f"code `{tok}` from original missing in rewrite", excerpt)
            )

    # 3. URLs and Markdown link targets
    rew_urls = Counter(u for _, u, _ in rew["urls"])
    for line, u, excerpt in orig["urls"]:
        if rew_urls[u] > 0:
            rew_urls[u] -= 1
        else:
            findings.append(
                Finding(line, "fidelity-url", f"URL or link target '{u}' from original missing in rewrite", excerpt)
            )

    # 4. Numbers and quantifiers (for example, '40+' stays '40+', not '40' or '40-odd')
    rew_nums = Counter(n for _, n, _ in rew["numbers"])
    for line, n, excerpt in orig["numbers"]:
        if rew_nums[n] > 0:
            rew_nums[n] -= 1
        else:
            findings.append(
                Finding(line, "fidelity-number", f"number '{n}' from original missing or altered in rewrite", excerpt)
            )

    # 5. Verbatim quoted strings
    rew_quotes = Counter(q for _, q, _ in rew["quotes"])
    for line, q, excerpt in orig["quotes"]:
        if rew_quotes[q] > 0:
            rew_quotes[q] -= 1
        else:
            findings.append(
                Finding(line, "fidelity-quote", f"quoted text \"{q[:60]}\" from original missing or altered in rewrite", excerpt)
            )

    # 6. Qualifiers, counted. Each one in the original needs its own counterpart in the rewrite
    # ('might fail' -> 'can fail' passes; 'fails' flags). Words like 'can' that the original
    # already had without hedging are taken out of the pool first.
    sources = orig["hedges"]
    baseline = Counter(tok for _, tok, _, fam in sources if fam is None)
    pool = Counter(tok for _, tok, _, _ in rew["hedges"]) - baseline
    keep_by_family = {name: keep for name, _, keep in HEDGE_FAMILIES}
    for line, tok, excerpt, fam in sources:
        if fam is None:
            continue
        options = [t for t in pool if pool[t] > 0 and any(re.fullmatch(alt, t) for alt in keep_by_family[fam])]
        if options:
            pool[tok if tok in options else options[0]] -= 1
        else:
            findings.append(
                Finding(line, "fidelity-certainty", f"qualifier '{tok}' from original has no counterpart in rewrite", excerpt)
            )

    findings.sort(key=lambda x: (x.line, x.rule))
    return findings


def check(
    text: str,
    strict: bool,
    select: set[str] | None = None,
    ignore: set[str] | None = None,
) -> list[Finding]:
    f: list[Finding] = []
    suppressions, unknown_directive_rules = parse_suppressions(text)
    classified, unclosed_fence = classify_lines(text)
    heading_lines = {no for no, _, kind in classified if kind == "heading"}
    lines = strip_markdown(text)
    raw_by_no = dict(enumerate(text.splitlines(), 1))

    if unclosed_fence:
        f.append(Finding(unclosed_fence, "unclosed-fence", "code fence never closed: nothing after it was checked", raw_by_no[unclosed_fence][:100]))

    for start, para in paragraphs(lines):
        sents = sentences(para)
        if len(sents) > 6:
            f.append(Finding(start, "paragraph-length", f"{len(sents)} sentences in one paragraph (max 6)", para[:80]))
        for s in sents:
            n = count_words(s)
            limit = 20 if is_imperative(s) else 25
            slack = 0 if strict else 3
            if n > limit + slack:
                kind = "instruction" if limit == 20 else "description"
                f.append(Finding(start, "sentence-length", f"{n} words ({kind} max {limit})", s[:100]))

    swaps = {**SWAP_RES, **STRICT_SWAP_RES} if strict else SWAP_RES
    alternatives = {**SWAPS, **STRICT_ONLY_SWAPS}
    for no, line in lines:
        if not line.strip():
            continue
        low = line.lower()
        if ";" in line:
            f.append(Finding(no, "semicolon", "semicolon: write two sentences or a list", line.strip()[:100]))
        # An en dash between digits is a range (10–15), not sentence glue.
        if "—" in line or " -- " in line or re.search(r"(?<!\d)–|–(?!\d)", line):
            f.append(Finding(no, "dash", "dash as sentence glue: use a period, comma, colon or parentheses", line.strip()[:100]))
        for m in PASSIVE_RE.finditer(line):
            if is_participle(m.group(1)):
                f.append(Finding(no, "passive", f"possible passive voice: '{m.group(0)}'", line.strip()[:100]))
        for m in MODAL_PASSIVE_RE.finditer(line):
            if is_participle(m.group(1)):
                f.append(Finding(no, "modal-passive", f"modal + passive: '{m.group(0)}'", line.strip()[:100]))
        for m in PERFECT_RE.finditer(line):
            if m.group(1).lower() in ("been", "gone", "become") or is_participle(m.group(1)):
                f.append(Finding(no, "perfect-tense", f"perfect tense: '{m.group(0)}'", line.strip()[:100]))
        for m in PROGRESSIVE_RE.finditer(line):
            w = m.group(1).lower()
            if w not in ING_NOUN_OK and w not in ING_ADJECTIVE:
                f.append(Finding(no, "progressive", f"progressive tense: '{m.group(0)}'", line.strip()[:100]))
        if no not in heading_lines:  # STE allows "-ing" in titles
            for m in re.finditer(r"(?:^|[.,;:]\s+|\b(?:by|while|when|after|before)\s+)(\w+ing)\b", line, re.I):
                w = m.group(1).lower()
                if w not in ING_NOUN_OK and len(w) > 4:
                    f.append(Finding(no, "ing-form", f"'-ing' verb form: '{m.group(1)}'", line.strip()[:100]))
        for p in PHRASAL:
            if re.search(rf"\b{re.escape(p)}\b", low):
                f.append(Finding(no, "phrasal-verb", f"phrasal verb '{p}'", line.strip()[:100]))
        for pat, rule, msg in TELLS:
            if re.search(pat, line, re.I):
                f.append(Finding(no, rule, msg, line.strip()[:100]))
        if re.search(r"[“”‘’]", raw_by_no.get(no, "")):
            f.append(Finding(no, "curly-quotes", "curly quotes: use straight quotes in Markdown and code", line.strip()[:100]))
        if strict:
            if CONTRACTION_RE.search(line):
                f.append(Finding(no, "contraction", "contraction (not permitted in strict mode)", line.strip()[:100]))
            if re.search(r"\b(?:check|test)(?:s|ed)?\s+(?:the|a|an|that|if|your|all)\b", low):
                f.append(Finding(no, "noun-only", "'check'/'test' used as a verb (STE: noun only)", line.strip()[:100]))
        for word, pattern in swaps.items():
            if pattern.search(low):
                f.append(Finding(no, "word", f"'{word}' -> {alternatives[word]}", line.strip()[:100]))

    filtered: list[Finding] = []
    for item in f:
        if select is not None and item.rule not in select:
            continue
        if ignore is not None and item.rule in ignore:
            continue
        if _is_suppressed(suppressions, item.line, item.rule):
            continue
        filtered.append(item)

    # A typo in a comment must not stay silent, so inline comments cannot hide these findings.
    if (select is None or "directive" in select) and (ignore is None or "directive" not in ignore):
        for no, name in unknown_directive_rules:
            filtered.append(Finding(no, "directive", f"unknown rule '{name}' in ste-check comment (see --list-rules)", name))

    filtered.sort(key=lambda x: (x.line, x.rule))
    return filtered


def summary(text: str) -> dict:
    paras = paragraphs(strip_markdown(text))
    sents = [s for _, p in paras for s in sentences(p)]
    counts = [count_words(s) for s in sents] or [0]
    return {
        "sentences": len(sents),
        "avg_words_per_sentence": round(sum(counts) / max(len(sents), 1), 1),
        "max_words_per_sentence": max(counts),
        "paragraphs": len(paras),
    }


def _parse_cli_rules(values: list[str], flag_name: str, ap: argparse.ArgumentParser) -> set[str]:
    rules: set[str] = set()
    for chunk in values:
        for item in chunk.split(","):
            name = item.strip().lower()
            if name:
                rules.add(name)
    unknown = sorted(rules - ALL_RULES)
    if unknown:
        ap.error(f"unknown rule(s) in {flag_name}: {', '.join(unknown)} (run --list-rules to see valid names)")
    return rules


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Heuristic linter for AI tells and STE-style English (not a compliance checker, not an AI detector).")
    ap.add_argument("files", nargs="*", help="files to check, or - for stdin")
    ap.add_argument("--strict", action="store_true", help="strict mode: exact limits, more word rules")
    ap.add_argument("--json", action="store_true", help="output JSON")
    ap.add_argument("--select", action="append", default=[], metavar="RULES", help="comma-separated rule names to run (repeatable)")
    ap.add_argument("--ignore", action="append", default=[], metavar="RULES", help="comma-separated rule names to skip (repeatable)")
    ap.add_argument("--max-findings", type=int, default=0, metavar="N", help="exit 0 unless total findings exceed N (default 0)")
    ap.add_argument("--list-rules", action="store_true", help="print all supported rule names and exit")
    ap.add_argument(
        "--compare",
        nargs=2,
        metavar=("ORIGINAL", "REWRITE"),
        help="compare original and rewritten files for dropped numbers, code, URLs, quotes, or uncertainty",
    )
    args = ap.parse_args(argv)

    if args.list_rules:
        names = sorted(ALL_RULES)
        if args.json:
            print(json.dumps(names, indent=2))
        else:
            for name in names:
                print(name)
        return 0

    if args.max_findings < 0:
        ap.error("--max-findings must be a non-negative integer")

    if args.compare and args.files:
        ap.error("--compare cannot be combined with positional files")
    if not args.compare and not args.files:
        ap.error("the following arguments are required: files")

    select = _parse_cli_rules(args.select, "--select", ap) if args.select else None
    ignore = _parse_cli_rules(args.ignore, "--ignore", ap) if args.ignore else None

    def read(path: str) -> str:
        try:
            return _read_input(path)
        except (OSError, UnicodeDecodeError) as exc:
            ap.error(f"cannot read {path}: {exc}")

    if args.compare:
        orig_path, rew_path = args.compare
        if orig_path == "-" and rew_path == "-":
            ap.error("cannot read both ORIGINAL and REWRITE from stdin")
        orig_text = read(orig_path)
        rew_text = read(rew_path)
        findings = [
            x for x in compare_texts(orig_text, rew_text)
            if (select is None or x.rule in select) and (ignore is None or x.rule not in ignore)
        ]
        orig_stats = summary(orig_text)
        rew_stats = summary(rew_text)
        if args.json:
            payload = {
                "original": orig_path,
                "rewrite": rew_path,
                "original_stats": orig_stats,
                "rewrite_stats": rew_stats,
                "findings": [asdict(x) for x in findings],
            }
            print(json.dumps(payload, indent=2))
        else:
            print(
                f"compare {orig_path} -> {rew_path}: {len(findings)} finding(s) | "
                f"original {orig_stats['sentences']} sentences, rewrite {rew_stats['sentences']} sentences"
            )
            for x in findings:
                print(f"  {x.line:>4}  {x.rule:<18} {x.message}")
        return 1 if len(findings) > args.max_findings else 0

    total = 0
    report = []
    for path in args.files:
        text = read(path)
        findings = check(text, args.strict, select=select, ignore=ignore)
        total += len(findings)
        stats = summary(text)
        if args.json:
            report.append({"file": path, "stats": stats, "findings": [asdict(x) for x in findings]})
            continue
        print(f"{path}: {len(findings)} finding(s) | {stats['sentences']} sentences, "
              f"avg {stats['avg_words_per_sentence']} words, max {stats['max_words_per_sentence']}")
        for x in findings:
            print(f"  {x.line:>4}  {x.rule:<16} {x.message}")
    if args.json:
        print(json.dumps(report, indent=2))
    return 1 if total > args.max_findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
