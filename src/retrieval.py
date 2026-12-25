# Finds the policy lines that match a question (simple keyword search)
import re
from pathlib import Path

POLICY_FOLDER = Path(__file__).parent.parent / "data" / "policies"

# Common words that do not tell us what the question is about
STOP_WORDS = {
    "a", "an", "the", "is", "are", "my", "i", "to", "of", "and", "or", "it",
    "do", "does", "how", "what", "who", "when", "can", "be", "for", "on",
    "in", "with", "you", "your", "we", "our", "me", "should", "must"
}


# Turns a sentence into a set of useful words
def get_words(text):
    words = set()
    for word in re.findall(r"[a-z]+", text.lower()):
        if word in STOP_WORDS:
            continue
        # Treat "requires" and "require" as the same word
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        words.add(word)
    return words


# Returns the best matching lines, or an empty list if there is no evidence
def search(question):
    question_words = get_words(question)
    results = []

    for path in sorted(POLICY_FOLDER.glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            # Only the bullet lines are rules
            if not line.startswith("- "):
                continue
            score = len(question_words & get_words(line))
            # One shared word is too weak to count as evidence
            if score >= 2:
                results.append({"source": path.name, "text": line[2:], "score": score})

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:2]
