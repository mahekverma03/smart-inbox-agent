"""
classify.py
-----------
Classifies emails into categories using a zero-shot classification model
from HuggingFace. "Zero-shot" means we DON'T need to train or label any
data ourselves — we just define category names and the model figures out
which one fits best.

Model used: facebook/bart-large-mnli
(Downloads automatically the first time you run this — ~1.6GB)
"""

from transformers import pipeline

# Define the categories your inbox will be sorted into.
# Feel free to customize these based on your own inbox patterns.
CATEGORIES = [
    "urgent / action required",
    "academic / college related",
    "job or internship opportunity",
    "promotional / newsletter",
    "personal",
]

# Load the zero-shot classification pipeline once (reused for all emails)
_classifier = None


def _get_classifier():
    global _classifier
    if _classifier is None:
        print("Loading classification model (first run may take a minute)...")
        _classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli",
        )
    return _classifier


def classify_email(subject, body, candidate_labels=None):
    """
    Classifies a single email and returns:
    {
        "label": str,        # best matching category
        "confidence": float  # confidence score (0-1)
    }
    """
    if candidate_labels is None:
        candidate_labels = CATEGORIES

    classifier = _get_classifier()

    # Combine subject + first part of body for context (truncate to avoid
    # exceeding model's input length limits)
    text = f"Subject: {subject}\n\n{body}"[:1000]

    result = classifier(text, candidate_labels)

    return {
        "label": result["labels"][0],
        "confidence": round(result["scores"][0], 3),
    }


if __name__ == "__main__":
    # Quick test with a sample email
    sample_subject = "Internship Opportunity at TechCorp"
    sample_body = "We were impressed by your resume and would like to invite you for an interview."

    result = classify_email(sample_subject, sample_body)
    print(f"Predicted category: {result['label']} (confidence: {result['confidence']})")
