# sentiment_analyzer.py
# This file uses the FinBERT AI model to analyze the sentiment of a news headline.
# FinBERT is a finance-specific AI model from HuggingFace.
# It reads a headline and tells us: Positive, Negative, or Neutral.

from transformers import pipeline

print("Loading FinBERT model... (first time takes 1-2 minutes)")

# Load the FinBERT model using HuggingFace's pipeline
# "text-classification" means we want to classify text into categories
finbert = pipeline(task="text-classification", model="ProsusAI/finbert")

print("FinBERT model loaded successfully!")


def analyze_sentiment(headline):
    """
    Analyze the sentiment of one news headline.
    Returns a dictionary: {"sentiment": "Positive", "score": 0.95}
    """

    print(f"Analyzing: {headline[:60]}...")

    # Run the headline through FinBERT
    result = finbert(headline)[0]

    # Extract the label and score from the result
    sentiment = result["label"].capitalize()   # e.g., "positive" -> "Positive"
    score     = round(result["score"], 2)      # e.g., 0.9543 -> 0.95

    print(f"Result: {sentiment} with score {score}")

    return {"sentiment": sentiment, "score": score}


# Test this file directly
if __name__ == "__main__":

    test_headlines = [
        "Tesla stock jumps 10% after beating earnings expectations!",
        "Tesla recalls 50,000 cars due to serious safety issues.",
        "Tesla CEO plans to attend tech conference next Tuesday."
    ]

    print("\n--- Testing FinBERT Sentiment Analyzer ---")
    for headline in test_headlines:
        analyze_sentiment(headline)
