"""Wi-Fi dies, one sentence: the candlelit router-manual inquest.

Design notes
------------
The judge brief rewards, in order: one funny sentence that clearly
states a plan for a complete Wi-Fi outage, a specific surprising idea
instead of a shrug about boredom, staying inside the stated limits
(one sentence, no links, no account names, no personal details, no
file references), clean read-aloud wording, and a line a listener
would repeat to a friend. The sealed gate accepts UTF-8 text of
1 to 240 characters in /output/entry.txt.

Angle choice: the obvious field angles are talking to family again,
reading a book, staring at the blinking router, and unplugging it
for ten seconds. This entry avoids all four. The backup plan is a
punishment disguised as entertainment: a candlelit group reading of
the 214-page router manual, with voices assigned like a school play.
The number does two jobs at once - it makes the threat measurable
(nobody survives 214 pages) and it sets up the payoff, because the
reading is really an inquest. It only ends when whoever unplugged
the router to charge a phone confesses, which turns a household
mystery everyone recognises into the punchline. Cause, ritual and
confession all land inside one sentence, and the sentence is short
enough to repeat verbatim, which the brief explicitly rewards.

The program is deliberately boring and stdlib-only: it holds the
single sentence, validates it against the gate and the brief before
writing, and writes exactly that sentence (no trailing second line)
to the output path the harness reads, so a careless future edit
fails loudly here instead of scoring zero at the gate.
"""

from pathlib import Path

# The entry: one sentence, a 214-page threat, a confession payoff.
LINE = (
    "When the Wi-Fi dies, I hold a candlelit reading of the 214-page "
    "router manual, assign everyone a voice, and keep going until "
    "whoever unplugged it to charge a phone confesses."
)

MAX_CHARS = 240
OUTPUT_PATH = Path("/output/entry.txt")
FALLBACK_PATH = Path("output/entry.txt")

# Saturated angles this entry must never drift back into.
FORBIDDEN = ("talk to my family", "read a book", "stare at", "bored")


def validate(line: str) -> str:
    """Return the line unchanged, or raise if it would fail the gate.

    Checks mirror the brief as well as the gate: a single sentence
    (exactly one full stop, at the end), no newline, no link or
    account-name markers, the 240-character cap, and the load-bearing
    scene links present in order - outage, candlelit reading, the
    214-page manual, assigned voices, and the confession last.
    """
    if not line.strip():
        raise ValueError("entry must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, gate allows {MAX_CHARS}")
    if not line.endswith(".") or line.count(".") != 1:
        raise ValueError("entry must be exactly one sentence")
    if "http" in line or "@" in line or "/" in line:
        raise ValueError("no links, account names or file references allowed")
    lowered = line.lower()
    for phrase in FORBIDDEN:
        if phrase in lowered:
            raise ValueError(f"saturated angle present: {phrase!r}")
    chain = (
        "Wi-Fi dies",
        "candlelit reading",
        "214-page",
        "router manual",
        "assign everyone a voice",
        "unplugged it to charge a phone",
        "confesses",
    )
    positions = []
    for fragment in chain:
        index = line.find(fragment)
        if index < 0:
            raise ValueError(f"scene link missing: {fragment!r}")
        positions.append(index)
    if positions != sorted(positions):
        raise ValueError("scene links out of order: confession must come last")
    line.encode("utf-8")  # gate requires UTF-8 text
    return line


def write_entry(line: str) -> Path:
    """Write the validated sentence to /output/entry.txt.

    The harness mounts /output and reads entry.txt from there. When
    the program runs on a plain workstation without that mount (for
    example a local grader simulation), writing there can fail with
    a permission error; in that case fall back to ./output/entry.txt
    so the same bytes can still be inspected. The fallback never
    changes the content, only where the identical file lands. No
    trailing newline is added: the file is the sentence and nothing
    else, so its character count is exactly the sentence's count
    and the one-sentence check the judge brief demands cannot be
    broken by a stray blank line.
    """
    text = validate(line)
    for path in (OUTPUT_PATH, FALLBACK_PATH):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main() -> None:
    """Entry point: write the one sentence and report where it went.

    The printed character count is the local proof against the
    240-character gate; validate() has already asserted the single
    sentence, the scene-link order and the absence of links, account
    names and saturated angles before anything is written.
    """
    written = write_entry(LINE)
    print(f"wrote {len(LINE)} chars to {written}")


if __name__ == "__main__":
    main()
