from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .models import Issue


def find_similar_issue(title, description):

    existing = list(Issue.objects.all())

    if not existing:
        return None, 0

    texts = []

    for issue in existing:
        texts.append(issue.title + " " + issue.description)

    texts.append(title + " " + description)

    vectorizer = TfidfVectorizer()

    try:
        vectors = vectorizer.fit_transform(texts)
    except ValueError:
        return None, 0

    scores = cosine_similarity(
        vectors[-1], vectors[:-1]
    )[0]

    best_index = scores.argmax()

    score = round(float(scores[best_index]) * 100, 2)

    if score >= 40:
        return existing[best_index], score

    return None, 0