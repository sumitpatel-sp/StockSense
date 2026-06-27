# data_processor.py
# This file organizes all the headlines and sentiment results into a neat table.
# It uses Pandas (like Excel in Python) to calculate percentages and find key headlines.

import pandas as pd
import os
from datetime import datetime


def predict_market_signal(positive_pct, negative_pct, neutral_pct):
    """
    Predicts a simple market signal based on the sentiment percentages.

    This is a RULE-BASED heuristic (not a guaranteed prediction).
    Research shows that strong positive news sentiment often correlates
    with stock price increases the next day, and vice versa.

    Returns a dictionary with:
        - signal:      "Bullish", "Bearish", or "Neutral"
        - emoji:       an indicator icon
        - confidence:  "High", "Moderate", or "Low"
        - explanation: a simple sentence explaining why
    """

    # Rule 1: If more than 60% of headlines are Positive → Bullish signal
    if positive_pct >= 60:
        return {
            "signal":      "Bullish",
            "emoji":       "UP",
            "confidence":  "High" if positive_pct >= 75 else "Moderate",
            "explanation": f"{positive_pct}% of recent news is positive. Sentiment suggests the stock may rise tomorrow."
        }

    # Rule 2: If more than 60% of headlines are Negative → Bearish signal
    elif negative_pct >= 60:
        return {
            "signal":      "Bearish",
            "emoji":       "DOWN",
            "confidence":  "High" if negative_pct >= 75 else "Moderate",
            "explanation": f"{negative_pct}% of recent news is negative. Sentiment suggests the stock may fall tomorrow."
        }

    # Rule 3: Mixed or mostly Neutral → No clear signal
    else:
        return {
            "signal":      "Neutral",
            "emoji":       "SIDEWAYS",
            "confidence":  "Low",
            "explanation": f"News sentiment is mixed ({positive_pct}% positive, {negative_pct}% negative). No clear direction signal."
        }


def process_results(stock_name, headlines, sentiments):
    """
    Takes a list of headlines and their sentiment results.
    Returns a summary with percentages and the full data table.
    """

    print("Processing results...")

    # --- Step 1: Build a table (DataFrame) from the data ---

    # Create a list of rows, one row per headline
    rows = []
    for i, (headline, sentiment) in enumerate(zip(headlines, sentiments)):
        rows.append({
            "number":    i + 1,
            "date":      headline["date"],      # The date the article was published
            "headline":  headline["title"],     # The headline text
            "url":       headline["url"],       # The link to the original article
            "sentiment": sentiment["sentiment"],
            "score":     sentiment["score"]
        })

    # Convert the list of rows into a Pandas DataFrame (a table)
    df = pd.DataFrame(rows)

    # Sort by date — most recent news at the top (descending order)
    # ascending=False means largest (newest) date comes first
    df = df.sort_values(by="date", ascending=False).reset_index(drop=True)

    print(f"Table created with {len(df)} rows.")

    # --- Step 2: Count Positive, Negative, Neutral ---

    total    = len(df)
    positive = int((df["sentiment"] == "Positive").sum())
    negative = int((df["sentiment"] == "Negative").sum())
    neutral  = int((df["sentiment"] == "Neutral").sum())

    # Calculate percentages
    positive_pct = round((positive / total) * 100, 1)
    negative_pct = round((negative / total) * 100, 1)
    neutral_pct  = round((neutral  / total) * 100, 1)

    print(f"Positive: {positive_pct}%  |  Negative: {negative_pct}%  |  Neutral: {neutral_pct}%")

    # --- Step 3: Find the most positive and most negative headline ---

    positive_rows = df[df["sentiment"] == "Positive"]
    negative_rows = df[df["sentiment"] == "Negative"]

    most_positive = "No positive headlines found."
    most_negative = "No negative headlines found."

    if not positive_rows.empty:
        most_positive = df.loc[positive_rows["score"].idxmax(), "headline"]

    if not negative_rows.empty:
        most_negative = df.loc[negative_rows["score"].idxmax(), "headline"]

    # --- Step 4: Save results to a CSV file ---

    os.makedirs("results", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path  = f"results/{stock_name}_sentiment_{timestamp}.csv"
    df.to_csv(csv_path, index=False)
    print(f"Results saved to: {csv_path}")

    # --- Step 5: Generate a market signal prediction ---

    # Call our prediction function with the sentiment percentages
    prediction = predict_market_signal(positive_pct, negative_pct, neutral_pct)
    print(f"Market Signal: {prediction['signal']} ({prediction['confidence']} confidence)")

    # --- Step 6: Return everything in one dictionary ---

    return {
        "stock_name":      stock_name,
        "total":           total,
        "positive_count":  positive,
        "negative_count":  negative,
        "neutral_count":   neutral,
        "positive_pct":    positive_pct,
        "negative_pct":    negative_pct,
        "neutral_pct":     neutral_pct,
        "most_positive":   most_positive,
        "most_negative":   most_negative,
        "csv_path":        csv_path,
        "dataframe":       df,
        "prediction":      prediction   # The market signal prediction dictionary
    }


# Test this file directly with fake data
if __name__ == "__main__":

    fake_headlines = [
        "Tesla stock jumps 10% after earnings beat!",
        "Tesla recalls 50,000 cars due to safety issues.",
        "Elon Musk posts about upcoming product launch.",
        "Tesla beats delivery expectations this quarter.",
        "Tesla faces new lawsuit over Autopilot accident."
    ]

    fake_sentiments = [
        {"sentiment": "Positive", "score": 0.97},
        {"sentiment": "Negative", "score": 0.91},
        {"sentiment": "Neutral",  "score": 0.78},
        {"sentiment": "Positive", "score": 0.88},
        {"sentiment": "Negative", "score": 0.85}
    ]

    summary = process_results("TESLA", fake_headlines, fake_sentiments)

    print("\n--- Summary ---")
    for key, value in summary.items():
        if key != "dataframe":
            print(f"{key}: {value}")
