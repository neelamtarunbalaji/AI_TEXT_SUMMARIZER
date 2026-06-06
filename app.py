from flask import Flask, render_template, request
import nltk
from nltk.tokenize import sent_tokenize
from collections import Counter
import re

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

app = Flask(__name__)


def summarize_text(text, ratio=0.55):
    sentences = sent_tokenize(text)

    if len(sentences) < 3:
        return text

    words = re.findall(r'\w+', text.lower())

    stop_words = {
        "the", "a", "an", "and", "or", "is", "are",
        "was", "were", "in", "on", "at", "to",
        "for", "of", "with", "by", "from", "that",
        "this", "it", "as", "be", "has", "have"
    }

    filtered_words = [
        word for word in words
        if word not in stop_words
    ]

    word_freq = Counter(filtered_words)

    sentence_scores = {}

    for sentence in sentences:
        score = 0

        sentence_words = re.findall(
            r'\w+',
            sentence.lower()
        )

        for word in sentence_words:
            score += word_freq.get(word, 0)

        sentence_scores[sentence] = score

    ranked_sentences = sorted(
        sentence_scores,
        key=sentence_scores.get,
        reverse=True
    )

    keep_count = int(len(sentences) * ratio)

    selected = ranked_sentences[:keep_count]

    final_summary = []

    for sentence in sentences:
        if sentence in selected:
            final_summary.append(sentence)

    return " ".join(final_summary)


@app.route("/", methods=["GET", "POST"])
def home():

    summary = ""

    if request.method == "POST":

        text = request.form["text"]

        if text.strip():

            summary = summarize_text(
                text,
                ratio=0.55
            )

    return render_template(
        "index.html",
        summary=summary
    )


if __name__ == "__main__":
    app.run(debug=True)