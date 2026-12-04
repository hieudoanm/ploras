import csv
import re
from collections import Counter
from pathlib import Path

CSV_PATH = Path(__file__).with_name("publications.csv")
MD_PATH = Path(__file__).with_name("publications_analysis.md")

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "else", "when", "at",
    "from", "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "to", "of", "in", "on", "off",
    "over", "under", "again", "further", "once", "here", "there", "where", "why",
    "how", "all", "any", "both", "each", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "can", "will", "just", "don", "should", "now", "is", "are", "was", "were",
    "be", "been", "being", "have", "has", "had", "do", "does", "did", "of", "the",
    "after", "stroke", "language", "brain", "using", "based", "following",
}

WORD_RE = re.compile(r"[A-Za-z][A-Za-z’'\-]*")


def load_rows(path):
    rows = []
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows


def tokenize(text):
    return [w.lower() for w in WORD_RE.findall(text) if w.lower() not in STOP_WORDS and len(w) > 2]


def ngrams(words, n):
    return [" ".join(words[i : i + n]) for i in range(len(words) - n + 1)]


def main():
    rows = load_rows(CSV_PATH)

    journal_counter = Counter(row["journal"].strip() for row in rows if row["journal"].strip())

    word_counter = Counter()
    bigram_counter = Counter()
    trigram_counter = Counter()
    for row in rows:
        words = tokenize(row["title"])
        word_counter.update(words)
        bigram_counter.update(ngrams(words, 2))
        trigram_counter.update(ngrams(words, 3))

    lines = []
    lines.append("# Publication Analysis")
    lines.append("")
    lines.append(f"Total entries: {len(rows)}")
    lines.append("")

    lines.append("## Most common journals (top 10)")
    lines.append("")
    lines.append("| Rank | Journal | Count |")
    lines.append("|------|---------|-------|")
    for i, (journal, count) in enumerate(journal_counter.most_common(10), start=1):
        lines.append(f"| {i} | {journal} | {count} |")
    lines.append("")

    lines.append("## Most common keywords (top 10 single words)")
    lines.append("")
    lines.append("| Rank | Keyword | Count |")
    lines.append("|------|---------|-------|")
    for i, (word, count) in enumerate(word_counter.most_common(10), start=1):
        lines.append(f"| {i} | {word} | {count} |")
    lines.append("")

    lines.append("## Most common keyword bigrams (top 10)")
    lines.append("")
    lines.append("| Rank | Bigram | Count |")
    lines.append("|------|--------|-------|")
    for i, (bigram, count) in enumerate(bigram_counter.most_common(10), start=1):
        lines.append(f"| {i} | {bigram} | {count} |")
    lines.append("")

    lines.append("## Most common keyword trigrams (top 10)")
    lines.append("")
    lines.append("| Rank | Trigram | Count |")
    lines.append("|------|---------|-------|")
    for i, (trigram, count) in enumerate(trigram_counter.most_common(10), start=1):
        lines.append(f"| {i} | {trigram} | {count} |")
    lines.append("")

    MD_PATH.write_text("\n".join(lines) + "\n")
    print(f"Wrote {MD_PATH}")


if __name__ == "__main__":
    main()
