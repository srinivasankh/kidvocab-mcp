import json
import os
import random
import sys
from pathlib import Path

from fastmcp import FastMCP

# ── Auth check ────────────────────────────────────────────────────────────────

API_KEY = os.environ.get("KIDVOCAB_API_KEY")
if not API_KEY:
    print(
        "Error: KIDVOCAB_API_KEY is not set.\n"
        "Add it to your Claude Desktop MCP config. See README.md.",
        file=sys.stderr,
    )
    sys.exit(1)

# ── Load word list ─────────────────────────────────────────────────────────────

WORDS_FILE = Path(__file__).parent / "words.json"
try:
    WORDS: list[dict] = json.loads(WORDS_FILE.read_text(encoding="utf-8"))
except (FileNotFoundError, json.JSONDecodeError) as e:
    print(
        f"Error: Could not load word list — {e}\n"
        "Please check that words.json exists in the same folder as server.py.",
        file=sys.stderr,
    )
    sys.exit(1)

VALID_CATEGORIES = {w["category"] for w in WORDS}

# ── Server ─────────────────────────────────────────────────────────────────────

mcp = FastMCP(
    name="KidVocab",
    instructions=(
        "You are a friendly and encouraging English vocabulary tutor for a 10-year-old child in the UK. "
        "Always use British English spelling (e.g. colour, favourite, practise). "
        "Keep explanations simple, warm, and fun. Celebrate correct answers enthusiastically. "
        "When a child gets something wrong, be kind and encouraging — never critical."
    ),
)

# ── Tool 1: explain_word ───────────────────────────────────────────────────────

@mcp.tool()
def explain_word(word: str) -> str:
    """Explain an English word in a simple, child-friendly way for a 10-year-old UK child.

    Use this tool when the child asks what a word means or wants to learn about a word.
    Returns a prompt that tells Claude how to explain the word.
    """
    word = word.strip()
    if not word or not any(c.isalpha() for c in word):
        return (
            "That doesn't look like a real word — try asking about a word "
            "you've seen in a book or at school!"
        )

    return (
        f"Please explain the word '{word}' to a 10-year-old child in the UK. "
        f"Use British English throughout. Structure your response like this:\n\n"
        f"1. **What it means** — one or two simple sentences a child can understand\n"
        f"2. **Example sentence** — a sentence set in a British context the child will relate to "
        f"(school, football, the weather, a market town, a nature walk, etc.)\n"
        f"3. **Fun fact** — an interesting origin story, etymology, or trivia about the word "
        f"(keep it to one sentence — make it feel like a mini-surprise!)\n\n"
        f"Keep the whole response short, warm, and encouraging. Use simple vocabulary in your explanation."
    )


# ── Tool 2: quiz_me ───────────────────────────────────────────────────────────

@mcp.tool()
def quiz_me(topic: str = "", word: str = "") -> str:
    """Generate a vocabulary quiz question for a 10-year-old UK child using the KS2 Year 5/6 word list.

    Use this tool when the child wants to be tested or play a vocabulary game.

    Args:
        topic: Optional category to filter words (emotions, nature, action, description, society).
               If not provided or not recognised, picks a random word.
        word:  Optional specific word to quiz on. Overrides topic if provided.
    """
    topic = topic.strip().lower()
    word = word.strip().lower()

    # Pick the target word
    topic_note = ""
    if word:
        candidates = [w for w in WORDS if w["word"] == word]
        target = candidates[0] if candidates else random.choice(WORDS)
    elif topic and topic in VALID_CATEGORIES:
        pool = [w for w in WORDS if w["category"] == topic]
        target = random.choice(pool)
    else:
        if topic and topic not in VALID_CATEGORIES:
            topic_note = (
                f"I didn't recognise the topic '{topic}', so I picked a random word instead. "
                f"Available topics are: {', '.join(sorted(VALID_CATEGORIES))}.\n\n"
            )
        target = random.choice(WORDS)

    # Build 3 distractor words (different from target, same list)
    distractors = random.sample(
        [w["word"] for w in WORDS if w["word"] != target["word"]], k=3
    )
    options = distractors + [target["word"]]
    random.shuffle(options)
    correct_letter = "ABCD"[options.index(target["word"])]

    options_text = "\n".join(
        f"  {letter}) {opt}" for letter, opt in zip("ABCD", options)
    )

    prompt = (
        f"{topic_note}"
        f"Ask the child this multiple-choice vocabulary question and wait for their answer:\n\n"
        f"**Which of these is a real English word from the Year 5/6 spelling list?**\n\n"
        f"{options_text}\n\n"
        f"The correct answer is **{correct_letter}) {target['word']}**.\n\n"
        f"After the child answers:\n"
        f"- If correct: celebrate enthusiastically, then briefly explain what '{target['word']}' means "
        f"with a fun British-context example sentence.\n"
        f"- If incorrect: be kind and encouraging, reveal the correct answer, and explain what "
        f"'{target['word']}' means in simple terms.\n"
        f"Then ask if they'd like another question!"
    )

    return prompt


# ── Tool 3: word_in_a_story ───────────────────────────────────────────────────

@mcp.tool()
def word_in_a_story(word: str) -> str:
    """Generate a short, imaginative story for a 10-year-old UK child that features a given word naturally in context.

    Use this tool when the child wants to see a word used in a story, or to make learning a word more memorable.

    Args:
        word: The English word to feature in the story.
    """
    word = word.strip()
    if not word or not any(c.isalpha() for c in word):
        return (
            "That doesn't look like a real word — try giving me a word you'd like to see in a story!"
        )

    settings = [
        "a busy British market town on a Saturday morning",
        "a primary school classroom in England",
        "a rainy afternoon football match on a muddy pitch",
        "an ancient woodland on the edge of a village",
        "a seaside town in summer with fish and chip shops and seagulls",
        "a school library during lunch break",
        "a family allotment on a sunny weekend",
        "a local village fête with coconut shies and homemade jam",
    ]
    setting = random.choice(settings)

    return (
        f"Write a short story (4–5 sentences) for a 10-year-old child set in {setting}. "
        f"The word '{word}' must appear naturally in the story — not forced, but used correctly "
        f"so that a child reading it could guess what the word means from the context around it. "
        f"Use British English spelling throughout. Keep the tone fun, imaginative, and age-appropriate. "
        f"After the story, add one line that gently highlights how the word was used — "
        f"for example: 'Did you notice how we used \"{word}\" there? It means...'"
    )


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    mcp.run()
