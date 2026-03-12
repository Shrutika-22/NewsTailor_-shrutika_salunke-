"""
Train LDA topic model on article bodies using gensim.
Trains 10-topic model, updates articles.json with topic distributions,
and saves model + dictionary as data/lda_model.pkl.
"""
import json
import os
import re
import string
import pickle
from gensim import corpora
from gensim.models import LdaMulticore

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
ARTICLES_PATH = os.path.join(DATA_DIR, "articles.json")
LDA_MODEL_PATH = os.path.join(DATA_DIR, "lda_model.pkl")
NUM_TOPICS = 10

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "was", "are", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "dare",
    "ought", "used", "it", "its", "this", "that", "these", "those", "i",
    "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she",
    "her", "hers", "herself", "itself", "they", "them", "their", "theirs",
    "themselves", "what", "which", "who", "whom", "when", "where", "why",
    "how", "all", "each", "every", "both", "few", "more", "most", "other",
    "some", "such", "no", "nor", "not", "only", "own", "same", "so", "than",
    "too", "very", "just", "because", "as", "until", "while", "about",
    "between", "through", "during", "before", "after", "above", "below",
    "up", "down", "out", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "if", "also", "said", "says", "new", "one",
    "two", "first", "last", "long", "great", "little", "right", "old",
    "big", "even", "still", "us", "mr", "mrs", "ms",
}


def clean_and_tokenize(text: str) -> list:
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[{}]".format(re.escape(string.punctuation)), " ", text)
    text = re.sub(r"\d+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 2]
    return tokens


def main():
    print(f"Loading articles from {ARTICLES_PATH}...")
    with open(ARTICLES_PATH, "r", encoding="utf-8") as f:
        articles = json.load(f)
    print(f"Loaded {len(articles)} articles.")

    print("Tokenizing article bodies...")
    texts = []
    for i, article in enumerate(articles):
        tokens = clean_and_tokenize(article["body"])
        texts.append(tokens)
        if (i + 1) % 2000 == 0:
            print(f"  Tokenized {i + 1}/{len(articles)}...")

    print("Building dictionary...")
    dictionary = corpora.Dictionary(texts)
    dictionary.filter_extremes(no_below=10, no_above=0.5, keep_n=10000)
    print(f"Dictionary size: {len(dictionary)} terms")

    print("Converting to bag-of-words corpus...")
    corpus = [dictionary.doc2bow(text) for text in texts]

    print(f"Training LDA model with {NUM_TOPICS} topics...")
    lda_model = LdaMulticore(
        corpus=corpus,
        id2word=dictionary,
        num_topics=NUM_TOPICS,
        passes=10,
        workers=2,
        random_state=42,
        chunksize=2000,
        per_word_topics=False,
    )

    print("\n" + "=" * 60)
    print("TOP 10 KEYWORDS PER TOPIC")
    print("=" * 60)
    for topic_id in range(NUM_TOPICS):
        keywords = lda_model.show_topic(topic_id, topn=10)
        keyword_str = ", ".join([f"{word} ({weight:.3f})" for word, weight in keywords])
        print(f"\nTopic {topic_id}: {keyword_str}")

    print("\nAssigning topic distributions to articles...")
    for i, article in enumerate(articles):
        bow = corpus[i]
        topic_dist = lda_model.get_document_topics(bow, minimum_probability=0.01)
        lda_topics = [
            {"topicId": int(tid), "weight": round(float(w), 4)}
            for tid, w in topic_dist
        ]
        lda_topics.sort(key=lambda x: x["weight"], reverse=True)
        articles[i]["ldaTopics"] = lda_topics

        if (i + 1) % 2000 == 0:
            print(f"  Assigned topics to {i + 1}/{len(articles)} articles...")

    print(f"\nSaving updated articles to {ARTICLES_PATH}...")
    with open(ARTICLES_PATH, "w", encoding="utf-8") as f:
        json.dump(articles, f, indent=2, ensure_ascii=False)

    print(f"Saving LDA model to {LDA_MODEL_PATH}...")
    os.makedirs(os.path.dirname(LDA_MODEL_PATH) if os.path.dirname(LDA_MODEL_PATH) else DATA_DIR, exist_ok=True)
    with open(LDA_MODEL_PATH, "wb") as f:
        pickle.dump({
            "model": lda_model,
            "dictionary": dictionary,
            "num_topics": NUM_TOPICS,
        }, f)

    print("\nLDA training complete!")
    print(f"  Topics: {NUM_TOPICS}")
    print(f"  Dictionary size: {len(dictionary)}")
    print(f"  Corpus size: {len(corpus)}")
    print(f"  Model saved to: {LDA_MODEL_PATH}")


if __name__ == "__main__":
    main()
