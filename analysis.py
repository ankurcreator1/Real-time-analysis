import asyncio
import httpx
from textblob import TextBlob
from datetime import datetime
import random

class AetherStream:
    """
    A High-Performance Async Engine to correlate 
    live sentiment with market volatility.
    """
    def __init__(self, tickers):
        self.tickers = tickers
        self.sentiment_vault = {ticker: [] for ticker in tickers}

    async def fetch_market_data(self, ticker):
        """Simulates high-frequency price fetching."""
        async with httpx.AsyncClient() as client:
            # In a real scenario, use Binance or Alpaca API
            price = random.uniform(20000, 60000) if ticker == "BTC" else random.uniform(1500, 4000)
            return {"ticker": ticker, "price": round(price, 2), "timestamp": datetime.now()}

    async def analyze_sentiment(self, ticker):
        """Performs NLP on simulated real-time news fragments."""
        news_fragments = [
            f"Massive institutional adoption for {ticker}!",
            f"Regulatory concerns hitting {ticker} hard.",
            f"{ticker} network upgrade successful, efficiency up 40%."
        ]
        text = random.choice(news_fragments)
        analysis = TextBlob(text)
        
        # Polarity: -1.0 (Negative) to 1.0 (Positive)
        score = analysis.sentiment.polarity
        self.sentiment_vault[ticker].append(score)
        return score

    async def stream_engine(self, ticker):
        """The core loop managing the concurrency for a specific asset."""
        while True:
            price_task = self.fetch_market_data(ticker)
            sentiment_task = self.analyze_sentiment(ticker)
            
            # Execute both network-bound tasks concurrently
            data, score = await asyncio.gather(price_task, sentiment_task)
            
            # Visualizing the output for the dashboard
            sentiment_label = "🚀 BULLISH" if score > 0 else "🔻 BEARISH"
            print(f"[{data['timestamp'].strftime('%H:%M:%S')}] {ticker} | "
                  f"Price: ${data['price']} | Sentiment: {score:+.2f} {sentiment_label}")
            
            await asyncio.sleep(2)  # Non-blocking sleep

async def main():
    print("--- Initializing AetherStream Real-Time Engine ---")
    engine = AetherStream(["BTC", "ETH", "SOL"])
    
    # Launch concurrent tasks for all tracked assets
    await asyncio.gather(*(engine.stream_engine(t) for t in engine.tickers))

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStream halted by user.")