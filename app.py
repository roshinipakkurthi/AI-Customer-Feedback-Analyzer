
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="AI Customer Feedback Analyzer",
    page_icon="💬",
    layout="wide"
)

# Sentiment keywords
positive_words = [
    "good", "great", "excellent", "amazing", "love",
    "happy", "best", "perfect", "fast", "quality",
    "helpful", "wonderful", "satisfied", "awesome"
]

negative_words = [
    "bad", "poor", "terrible", "hate", "worst",
    "disappointed", "awful", "slow", "problem",
    "broken", "expensive", "unhappy", "defective"
]

def analyze_sentiment(feedback):
    words = str(feedback).lower().split()

    positive = sum(
        word.strip(".,!?;:") in positive_words
        for word in words
    )

    negative = sum(
        word.strip(".,!?;:") in negative_words
        for word in words
    )

    if positive > negative:
        sentiment = "Positive"
    elif negative > positive:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    return sentiment, positive, negative


# Application header
st.title("💬 AI Customer Feedback Analyzer")
st.write(
    "Analyze customer reviews and understand "
    "customer satisfaction through sentiment analysis."
)

st.divider()

# Single feedback analysis
st.header("1. Analyze Individual Feedback")

feedback = st.text_area(
    "Enter customer feedback:",
    placeholder="Example: The product is amazing and delivery was very fast..."
)

if st.button("Analyze Feedback", type="primary"):
    if feedback.strip():
        sentiment, positive, negative = analyze_sentiment(feedback)

        if sentiment == "Positive":
            st.success("Sentiment: Positive 😊")
        elif sentiment == "Negative":
            st.error("Sentiment: Negative 😞")
        else:
            st.info("Sentiment: Neutral 😐")

        col1, col2 = st.columns(2)
        col1.metric("Positive words", positive)
        col2.metric("Negative words", negative)
    else:
        st.warning("Please enter customer feedback.")

st.divider()

# Multiple feedback analysis
st.header("2. Analyze Multiple Customer Reviews")

uploaded_file = st.file_uploader(
    "Upload a CSV file containing customer feedback",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)

        st.subheader("Uploaded Dataset")
        st.dataframe(df.head(), use_container_width=True)

        column = st.selectbox(
            "Select the customer feedback column:",
            df.columns
        )

        if st.button("Analyze All Reviews", type="primary"):
            results = df.copy()

            analysis = results[column].apply(analyze_sentiment)

            results["Sentiment"] = analysis.apply(lambda x: x[0])
            results["Positive Words"] = analysis.apply(lambda x: x[1])
            results["Negative Words"] = analysis.apply(lambda x: x[2])

            st.session_state["analysis_results"] = results

        if "analysis_results" in st.session_state:
            results = st.session_state["analysis_results"]

            st.subheader("Analysis Results")
            st.dataframe(results, use_container_width=True)

            st.subheader("3. Customer Sentiment Dashboard")

            counts = results["Sentiment"].value_counts()

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Reviews", len(results))
            col2.metric(
                "Positive Reviews",
                int(counts.get("Positive", 0))
            )
            col3.metric(
                "Negative Reviews",
                int(counts.get("Negative", 0))
            )

            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                fig = px.pie(
                    names=counts.index,
                    values=counts.values,
                    title="Sentiment Distribution",
                    hole=0.4
                )
                st.plotly_chart(fig, use_container_width=True)

            with chart_col2:
                fig = px.bar(
                    x=counts.index,
                    y=counts.values,
                    title="Number of Reviews by Sentiment",
                    labels={
                        "x": "Sentiment",
                        "y": "Number of Reviews"
                    },
                    text_auto=True
                )
                st.plotly_chart(fig, use_container_width=True)

            csv = results.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download Analysis Results",
                data=csv,
                file_name="customer_feedback_analysis.csv",
                mime="text/csv"
            )

    except Exception as e:
        st.error(f"Error processing the CSV file: {e}")

st.divider()

st.caption("AI Customer Feedback Analyzer | Built with Python and Streamlit")
