# app.py
# This is the Streamlit frontend — the webpage the user sees and interacts with.
# Streamlit turns a Python script into a live website with no HTML or CSS needed.

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- Page setup (must be the first Streamlit command) ---
st.set_page_config(
    page_title="StockSense - AI Sentiment Analyzer",
    layout="wide"
)

# --- Custom CSS for a clean dark look ---
st.markdown("""
    <style>
    body { background-color: #0e1117; }
    .metric-box {
        background: #1c2333;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 1px solid #30363d;
    }
    .metric-value { font-size: 2.5rem; font-weight: 800; margin: 0; }
    .metric-label { color: #8b949e; font-size: 0.9rem; margin: 0; }
    .green  { color: #3fb950; }
    .red    { color: #f85149; }
    .yellow { color: #d29922; }
    </style>
""", unsafe_allow_html=True)


# --- Title and subtitle ---
st.markdown("<h1 style='text-align:center; color:#00d4aa;'>StockSense</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#8b949e;'>AI-Powered Stock News Sentiment Analyzer using FinBERT</p>", unsafe_allow_html=True)
st.divider()


# --- Input section ---
col_left, col_center, col_right = st.columns([1, 2, 1])

with col_center:
    st.subheader("Enter a Stock Name")
    stock_input  = st.text_input("Stock Name", value="TESLA", placeholder="e.g. APPLE, AMAZON")
    analyze_btn  = st.button("Analyze Sentiment", type="primary", use_container_width=True)


# --- Run analysis when button is clicked ---
if analyze_btn:

    if not stock_input.strip():
        st.error("Please enter a stock name!")

    else:
        stock_name = stock_input.strip().upper()

        # Show a loading spinner while we wait for the backend
        with st.spinner(f"Analyzing {stock_name}... This may take 30-60 seconds."):

            try:
                # Send the stock name to our FastAPI backend
                response = requests.post(
                    "http://localhost:8000/analyze",
                    json={"stock_name": stock_name},
                    timeout=120
                )
                data = response.json()

            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to the backend! Please run: python backend/main.py")
                st.stop()

        # If backend returned an error, show it
        if not data.get("success"):
            st.error(data.get("error", "Something went wrong."))
            st.stop()

        # --- Show results ---
        st.divider()
        st.success(f"Analysis complete for **{data['stock_name']}** — {data['total']} headlines analyzed in {data['time_taken']}s")

        st.write("")

        # --- Prediction Banner ---
        prediction = data["prediction"]

        # Choose banner color based on the signal
        if prediction["signal"] == "Bullish":
            banner_color   = "#1a3a2a"   # Dark green background
            signal_color   = "#3fb950"   # Green text
            signal_display = "BULLISH - Stock may go UP tomorrow"
        elif prediction["signal"] == "Bearish":
            banner_color   = "#3a1a1a"   # Dark red background
            signal_color   = "#f85149"   # Red text
            signal_display = "BEARISH - Stock may go DOWN tomorrow"
        else:
            banner_color   = "#2a2a1a"   # Dark yellow background
            signal_color   = "#d29922"   # Yellow text
            signal_display = "NEUTRAL - No clear direction"

        # Display the prediction as a styled banner
        st.markdown(f"""
            <div style="background:{banner_color}; border-radius:12px; padding:20px; border:1px solid {signal_color}; margin-bottom:16px;">
                <h3 style="color:{signal_color}; margin:0;">Market Signal: {signal_display}</h3>
                <p style="color:#c9d1d9; margin:6px 0 0 0;">Confidence: <b>{prediction['confidence']}</b> &nbsp;|&nbsp; {prediction['explanation']}</p>
                <p style="color:#8b949e; font-size:0.8rem; margin:6px 0 0 0;">
                    Disclaimer: This is a sentiment-based signal only, not financial advice.
                    Stock markets are influenced by many factors beyond news sentiment.
                </p>
            </div>
        """, unsafe_allow_html=True)

        # --- Section 1: 3 metric cards ---
        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown(f"""
                <div class="metric-box">
                    <p class="metric-value green">{data['positive_pct']}%</p>
                    <p class="metric-label">Positive ({data['positive_count']} headlines)</p>
                </div>""", unsafe_allow_html=True)

        with c2:
            st.markdown(f"""
                <div class="metric-box">
                    <p class="metric-value red">{data['negative_pct']}%</p>
                    <p class="metric-label">Negative ({data['negative_count']} headlines)</p>
                </div>""", unsafe_allow_html=True)

        with c3:
            st.markdown(f"""
                <div class="metric-box">
                    <p class="metric-value yellow">{data['neutral_pct']}%</p>
                    <p class="metric-label">Neutral ({data['neutral_count']} headlines)</p>
                </div>""", unsafe_allow_html=True)

        st.write("")

        # --- Section 2: Pie chart and Bar chart side by side ---
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("Sentiment Breakdown")

            pie_chart = go.Figure(data=[go.Pie(
                labels=["Positive", "Negative", "Neutral"],
                values=[data["positive_count"], data["negative_count"], data["neutral_count"]],
                hole=0.4,
                marker=dict(colors=["#3fb950", "#f85149", "#d29922"])
            )])
            pie_chart.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                height=350
            )
            st.plotly_chart(pie_chart, use_container_width=True)

        with chart_col2:
            st.subheader("Score Per Headline")

            # Build the bar chart from the headlines table
            df = pd.DataFrame(data["headlines_table"])
            colors = df["sentiment"].map({"Positive": "#3fb950", "Negative": "#f85149", "Neutral": "#d29922"})

            bar_chart = go.Figure(data=[go.Bar(
                x=[f"H{row['number']}" for _, row in df.iterrows()],
                y=df["score"],
                marker_color=colors.tolist(),
                text=df["sentiment"],
                textposition="outside"
            )])
            bar_chart.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                yaxis=dict(range=[0, 1.2], title="Score"),
                height=350,
                showlegend=False
            )
            st.plotly_chart(bar_chart, use_container_width=True)

        # --- Section 3: Best and worst headlines ---
        st.divider()
        st.subheader("Key Headlines")
        k1, k2 = st.columns(2)

        with k1:
            st.success(f"**Most Positive:** {data['most_positive']}")

        with k2:
            st.error(f"**Most Negative:** {data['most_negative']}")

        # --- Section 4: Full headlines table with separate source links ---
        st.divider()
        st.subheader("All Headlines with Sentiment")

        # Build a display table:
        # - "headline" column shows plain readable text
        # - "source" column shows a separate "Read More" clickable link
        display_df = df.copy()

        # Create a new "source" column with a small "Read More" link using HTML
        # The headline text stays as plain text — easy to read!
        display_df["source"] = display_df["url"].apply(
            lambda url: f'<a href="{url}" target="_blank">Read More</a>'
        )

        # Drop the raw url column (we replaced it with the clean "source" column)
        display_df = display_df.drop(columns=["url"])

        # Render the table with HTML so the "Read More" links are clickable
        st.markdown(
            display_df.to_html(escape=False, index=False),
            unsafe_allow_html=True
        )

        # --- Download button ---
        st.download_button(
            label="Download Results as CSV",
            data=df.to_csv(index=False),
            file_name=f"{stock_name}_sentiment.csv",
            mime="text/csv"
        )
