# main.py
# This is the FastAPI backend — the "engine" of the app.
# It runs a web server that the frontend (Streamlit) talks to.
# The frontend sends a stock name, and this file returns the full analysis.

import time
import sys
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add backend folder to path so we can import our other files
sys.path.insert(0, os.path.dirname(__file__))

from news_fetcher        import fetch_stock_news
from sentiment_analyzer  import analyze_sentiment
from data_processor      import process_results

# --- Create the FastAPI app ---
app = FastAPI(title="StockSense API", version="1.0")

# Allow the frontend to talk to the backend (CORS = browser security rule)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# --- Define what data the frontend must send us ---
class StockRequest(BaseModel):
    stock_name: str   # The stock name, e.g., "TESLA"


# --- Home endpoint: just to check the server is running ---
@app.get("/")
def home():
    return {"message": "StockSense API is running!"}


# --- Main endpoint: receives stock name, returns full sentiment analysis ---
@app.post("/analyze")
def analyze_stock(request: StockRequest):

    stock_name = request.stock_name.upper()
    print(f"\n--- New request received: {stock_name} ---")

    start_time = time.time()

    # Step 1: Fetch news headlines
    print("Step 1: Fetching news...")
    headlines = fetch_stock_news(stock_name)

    if not headlines:
        return {"success": False, "error": f"No news found for '{stock_name}'."}

    # Step 2: Run FinBERT on each headline
    print(f"Step 2: Running sentiment analysis on {len(headlines)} headlines...")
    sentiments = []
    for i, headline in enumerate(headlines):
        print(f"  Analyzing headline {i+1} of {len(headlines)}...")
        # headline is now a dictionary {"title": "...", "url": "..."}
        # We pass only the title text to FinBERT (AI doesn't need the URL)
        result = analyze_sentiment(headline["title"])
        sentiments.append(result)

    # Step 3: Process and organize results
    print("Step 3: Processing results...")
    summary = process_results(stock_name, headlines, sentiments)

    # Calculate how long the whole thing took
    time_taken = round(time.time() - start_time, 2)
    print(f"All done! Took {time_taken} seconds.")

    # Step 4: Build and return the final response
    return {
        "success":        True,
        "stock_name":     summary["stock_name"],
        "total":          summary["total"],
        "positive_count": summary["positive_count"],
        "negative_count": summary["negative_count"],
        "neutral_count":  summary["neutral_count"],
        "positive_pct":   summary["positive_pct"],
        "negative_pct":   summary["negative_pct"],
        "neutral_pct":    summary["neutral_pct"],
        "most_positive":  summary["most_positive"],
        "most_negative":  summary["most_negative"],
        "time_taken":     time_taken,
        "prediction":     summary["prediction"],        # Market signal prediction
        "headlines_table": summary["dataframe"].to_dict(orient="records")
    }

