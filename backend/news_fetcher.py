# news_fetcher.py
# This file fetches the latest news headlines for any stock from NewsAPI.

import os
from dotenv import load_dotenv
from newsapi import NewsApiClient
from datetime import datetime, timedelta

# Load the API key from the .env file
load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")


def search_newsapi(newsapi, query, from_date, to_date):
    """Helper function to call NewsAPI and return articles for a given query."""
    response = newsapi.get_everything(
        q=query,
        language="en",
        sort_by="relevancy",
        from_param=from_date,
        to=to_date,
        page_size=20
    )
    return response["articles"]


def fetch_stock_news(stock_name):
    """
    Fetch the latest news headlines for a given stock name.
    Uses a 3-level fallback strategy to handle stocks with low news coverage.
    """

    print(f"Fetching news for: {stock_name}")

    # Connect to NewsAPI using our key
    newsapi = NewsApiClient(api_key=NEWS_API_KEY)

    # Date ranges we will use
    today      = datetime.now().strftime("%Y-%m-%d")
    week_ago   = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    month_ago  = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    # -------------------------------------------------------
    # 3-Level Smart Search Strategy
    # -------------------------------------------------------
    # We try 3 different searches from most specific to most broad.
    # As soon as we find articles, we stop and use those results.
    # -------------------------------------------------------

    # Attempt 1: Exact phrase + "stock" keyword, last 7 days
    # Example query: '"Tata Silver" stock'
    print(f'Attempt 1: Searching for \'"{stock_name}" stock\' (last 7 days)...')
    articles = search_newsapi(newsapi, f'"{stock_name}" stock', week_ago, today)
    print(f"  Found: {len(articles)} articles")

    # Attempt 2: Exact phrase only, last 7 days (drop the word "stock")
    # Example query: '"Tata Silver"'
    if len(articles) == 0:
        print(f'Attempt 2: Searching for \'"{stock_name}"\' (last 7 days)...')
        articles = search_newsapi(newsapi, f'"{stock_name}"', week_ago, today)
        print(f"  Found: {len(articles)} articles")

    # Attempt 3: No quotes (broad match), last 30 days (widest possible search)
    # Example query: 'Tata Silver'
    if len(articles) == 0:
        print(f"Attempt 3: Broad search for '{stock_name}' (last 30 days)...")
        articles = search_newsapi(newsapi, stock_name, month_ago, today)
        print(f"  Found: {len(articles)} articles")

    # -------------------------------------------------------
    # If still nothing found after all 3 attempts, return empty
    # -------------------------------------------------------
    if len(articles) == 0:
        print(f"No news found for '{stock_name}' even after 3 attempts.")
        print("Tip: Try a shorter or different version of the company name.")
        print("     e.g., 'Tata' instead of 'Tata Silver', or 'Adani' instead of 'Adani Power'")
        return []

    # -------------------------------------------------------
    # Collect headline, URL, and date from each article
    # -------------------------------------------------------
    headlines = []
    for article in articles:
        title = article["title"]
        url   = article["url"]
        date  = article["publishedAt"]  # e.g., "2024-01-15T10:30:00Z"

        # Skip articles with no title or removed articles
        if title and "[Removed]" not in title:
            clean_date = date[:10]   # Keep only "2024-01-15" part
            headlines.append({"title": title, "url": url, "date": clean_date})

    print(f"Collected {len(headlines)} valid headlines.")
    print("News fetching done!")
    return headlines


# Test this file directly
if __name__ == "__main__":
    results = fetch_stock_news("Tata Silver")
    for i, item in enumerate(results):
        print(f"{i+1}. [{item['date']}] {item['title']}")
        print(f"   Link: {item['url']}")
