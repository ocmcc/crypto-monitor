"use client";

import { Activity, Bell, Database, Radio } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

type MarketTicker = {
  symbol: string;
  price: number;
  change_24h: number;
  volume_24h: number;
  source: string;
  timestamp: number;
};

const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const wsBaseUrl = process.env.NEXT_PUBLIC_WS_BASE_URL ?? "ws://localhost:8000";

const currencyFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 8,
});

const compactFormatter = new Intl.NumberFormat("en-US", {
  notation: "compact",
  maximumFractionDigits: 2,
});

export default function Home() {
  const [tickers, setTickers] = useState<MarketTicker[]>([]);
  const [connection, setConnection] = useState<"connecting" | "live" | "offline">("connecting");
  const [query, setQuery] = useState("");

  useEffect(() => {
    let closed = false;

    fetch(`${apiBaseUrl}/api/markets`)
      .then((response) => response.json())
      .then((snapshot: MarketTicker[]) => {
        if (!closed) {
          setTickers(snapshot);
        }
      })
      .catch(() => {
        if (!closed) {
          setConnection("offline");
        }
      });

    const websocket = new WebSocket(`${wsBaseUrl}/ws/markets`);

    websocket.onopen = () => setConnection("live");
    websocket.onmessage = (event) => setTickers(JSON.parse(event.data));
    websocket.onclose = () => setConnection("offline");
    websocket.onerror = () => setConnection("offline");

    return () => {
      closed = true;
      websocket.close();
    };
  }, []);

  const filteredTickers = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();
    return tickers
      .filter((ticker) => ticker.symbol.toLowerCase().includes(normalizedQuery))
      .sort((a, b) => Math.abs(b.change_24h) - Math.abs(a.change_24h));
  }, [query, tickers]);

  const mostVolatile = filteredTickers[0];
  const totalVolume = tickers.reduce((sum, ticker) => sum + ticker.volume_24h, 0);

  return (
    <main className="shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Market monitor</p>
          <h1>Crypto volatility dashboard</h1>
        </div>
        <div className={`status ${connection}`}>
          <Radio size={16} />
          <span>{connection}</span>
        </div>
      </header>

      <section className="metrics" aria-label="Market summary">
        <SummaryMetric
          icon={<Activity size={20} />}
          label="Tracked pairs"
          value={String(tickers.length)}
        />
        <SummaryMetric
          icon={<Bell size={20} />}
          label="Most volatile"
          value={mostVolatile ? mostVolatile.symbol : "--"}
          detail={mostVolatile ? `${mostVolatile.change_24h.toFixed(2)}%` : undefined}
        />
        <SummaryMetric
          icon={<Database size={20} />}
          label="24h volume"
          value={`$${compactFormatter.format(totalVolume)}`}
        />
      </section>

      <section className="panel">
        <div className="panelHeader">
          <div>
            <p className="eyebrow">Live feed</p>
            <h2>Token movement</h2>
          </div>
          <input
            aria-label="Filter symbol"
            placeholder="Filter symbol"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </div>

        <div className="table" role="table" aria-label="Market tickers">
          <div className="tableRow tableHead" role="row">
            <span>Pair</span>
            <span>Price</span>
            <span>24h Change</span>
            <span>24h Volume</span>
            <span>Source</span>
          </div>

          {filteredTickers.map((ticker) => (
            <div className="tableRow" role="row" key={ticker.symbol}>
              <strong>{ticker.symbol}</strong>
              <span>{currencyFormatter.format(ticker.price)}</span>
              <span className={ticker.change_24h >= 0 ? "positive" : "negative"}>
                {ticker.change_24h >= 0 ? "+" : ""}
                {ticker.change_24h.toFixed(2)}%
              </span>
              <span>${compactFormatter.format(ticker.volume_24h)}</span>
              <span>{ticker.source}</span>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}

function SummaryMetric({
  icon,
  label,
  value,
  detail,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  detail?: string;
}) {
  return (
    <article className="metric">
      <div className="metricIcon">{icon}</div>
      <div>
        <p>{label}</p>
        <strong>{value}</strong>
        {detail ? <span>{detail}</span> : null}
      </div>
    </article>
  );
}
