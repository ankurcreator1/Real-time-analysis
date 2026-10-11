# AetherStream

An async Python engine that streams live crypto prices, scores news sentiment, and tracks how sentiment correlates with short-term volatility, all in real time from the terminal.

> **Status:** prototype. Prices are real (Binance public API); the headline source is a stub you should replace with a real news feed.

---

## Features

- **Concurrent per-asset streams**: one `asyncio` task per ticker, price and sentiment fetched together with `asyncio.gather`
- **Live prices** from the Binance public REST API (no API key needed)
- **Sentiment scoring** with TextBlob polarity (-1.0 to +1.0), with a neutral band
- **Rolling volatility**: standard deviation of returns over a sliding window
- **Rolling correlation** between sentiment and price returns
- **Bounded memory** via `collections.deque(maxlen=N)`
- **Resilient loop**: exponential backoff on network errors, drift-corrected sleep, shared HTTP client
- CPU-bound NLP is moved off the event loop with `asyncio.to_thread`

## How it works

```
            ┌────────────── stream_engine(ticker) ──────────────┐
            │                                                   │
 Binance ──▶ fetch_price ─┐                                     │
                          ├─ asyncio.gather ─▶ rolling windows ─▶ volatility
 News feed ▶ analyze_sentiment ─┘                (deque)       └▶ correlation
            │                                                   │
            └───────────────▶ terminal output ◀─────────────────┘
```

Each ticker runs its own loop every `interval` seconds:

1. Fetch the latest price and a headline's sentiment concurrently.
2. Append both to fixed-size rolling windows.
3. Compute volatility (stdev of simple returns) and the Pearson correlation between returns and sentiment.
4. Print a one-line summary.

## Requirements

- Python **3.10+** (uses `statistics.correlation`)
- Internet access to `api.binance.com`

## Installation

```bash
git clone <your-repo-url>
cd aetherstream

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install httpx textblob
python -m textblob.download_corpora
```

Or with a `requirements.txt`:

```
httpx>=0.27
textblob>=0.18
```

## Usage

```bash
python aetherstream.py
```

Example output:

```
[14:02:11] BTC | $61,204.50 | sent +0.40 🚀 BULLISH | vol 0.00021 | corr +0.12
[14:02:11] ETH | $3,011.87  | sent -0.40 🔻 BEARISH | vol 0.00034 | corr -0.08
[14:02:11] SOL | $142.30    | sent +0.00 😐 NEUTRAL | vol n/a     | corr n/a
```

Press `Ctrl+C` to stop.

## Configuration

| Setting | Where | Default | Description |
|---|---|---|---|
| `SYMBOLS` | top of file | BTC, ETH, SOL | Maps display ticker to Binance symbol |
| `WINDOW` | top of file | `30` | Samples kept for rolling stats |
| `interval` | `AetherStream(...)` | `2.0` | Seconds between updates per ticker |
| Sentiment thresholds | `label()` | ±0.1 | Cutoffs for bullish / bearish / neutral |

## Connecting a real news source

`fetch_headline` is currently a placeholder. Replace it with an RSS feed, news API, or social source:

```python
async def fetch_headline(self, ticker):
    r = await self.client.get(f"https://your-news-api/headlines?q={ticker}")
    return r.json()["articles"][0]["title"]
```

Correlation is only meaningful if the text varies and reflects real events.

## Limitations

- With a 30-sample window at 2s intervals, correlation covers roughly one minute of data and is **very noisy**. Treat it as a demo metric, not a trading signal.
- TextBlob is a general-purpose lexicon model. For finance text, consider a finance-tuned model such as FinBERT.
- Binance may be geo-restricted in some regions; swap in another public price API if needed.
- Polling a REST endpoint is not true high-frequency data. For lower latency, use a WebSocket stream.

## Roadmap

- [ ] Real news / social sentiment ingestion
- [ ] FinBERT sentiment model
- [ ] Binance WebSocket price feed
- [ ] Live dashboard (Rich or web chart)
- [ ] Persist history to SQLite / CSV
- [ ] Lagged correlation (does sentiment lead price?)

## Disclaimer

This project is for learning and experimentation only. It is **not financial advice**, and nothing it outputs should be used to make trading decisions.
