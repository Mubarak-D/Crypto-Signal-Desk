const state = {
  symbol: "BTCUSDT",
  interval: "15m",
  limit: 500,
};

const API_BASE_URL = (window.CRYPTO_SIGNAL_API_BASE_URL || "").replace(/\/$/, "");

const els = {
  apiStatus: document.querySelector("#apiStatus"),
  symbol: document.querySelector("#symbolInput"),
  interval: document.querySelector("#intervalInput"),
  limit: document.querySelector("#limitInput"),
  refresh: document.querySelector("#refreshButton"),
  updatedAt: document.querySelector("#updatedAt"),
  signal: document.querySelector("#signalValue"),
  confidence: document.querySelector("#confidenceValue"),
  ring: document.querySelector("#confidenceRing"),
  entry: document.querySelector("#entryValue"),
  stop: document.querySelector("#stopValue"),
  target: document.querySelector("#targetValue"),
  bestOption: document.querySelector("#bestOptionValue"),
  actionNote: document.querySelector("#actionNote"),
  targetReturn: document.querySelector("#targetReturnValue"),
  risk: document.querySelector("#riskValue"),
  rewardRisk: document.querySelector("#rewardRiskValue"),
  bestScan: document.querySelector("#bestScan"),
  watchlist: document.querySelector("#watchlist"),
  accuracy: document.querySelector("#accuracyValue"),
  trades: document.querySelector("#tradesValue"),
  averageReturn: document.querySelector("#returnValue"),
  chart: document.querySelector("#priceChart"),
  chartMeta: document.querySelector("#chartMeta"),
  votes: document.querySelector("#votesList"),
};

function formatPrice(value) {
  return Number(value).toLocaleString(undefined, {
    maximumFractionDigits: value > 10 ? 2 : 6,
  });
}

function signalClass(signal) {
  if (signal === "BUY") return "buy";
  if (signal === "SELL") return "sell";
  return "hold";
}

function signalColor(signal) {
  if (signal === "BUY") return "#4cc38a";
  if (signal === "SELL") return "#ef6b5b";
  return "#d8b25c";
}

async function requestJson(url, options) {
  const response = await fetch(`${API_BASE_URL}${url}`, options);
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || response.statusText);
  }
  return response.json();
}

async function checkHealth() {
  try {
    await requestJson("/health");
    els.apiStatus.className = "status-pill ok";
    els.apiStatus.lastChild.textContent = " API online";
  } catch {
    els.apiStatus.className = "status-pill bad";
    els.apiStatus.lastChild.textContent = " API offline";
  }
}

async function refreshDashboard() {
  state.symbol = els.symbol.value.trim().toUpperCase() || "BTCUSDT";
  state.interval = els.interval.value;
  state.limit = Number(els.limit.value) || 500;
  els.symbol.value = state.symbol;
  els.refresh.disabled = true;
  els.refresh.textContent = "Refreshing";

  try {
    await requestJson(`/fetch/${state.symbol}?interval=${state.interval}&limit=${state.limit}`, { method: "POST" });
    const [signal, backtest, candles] = await Promise.all([
      requestJson(`/signal/${state.symbol}?interval=${state.interval}&limit=${state.limit}`),
      requestJson(`/backtest/${state.symbol}?interval=${state.interval}&limit=${state.limit}`),
      requestJson(`/candles/${state.symbol}?interval=${state.interval}&limit=120`),
    ]);
    loadRecommendations();
    renderSignal(signal);
    renderBacktest(backtest);
    renderChart(candles.candles);
    els.updatedAt.textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  } catch (error) {
    els.votes.innerHTML = `<div class="vote"><strong class="sell">Error</strong><small>${error.message}</small><b>!</b></div>`;
  } finally {
    els.refresh.disabled = false;
    els.refresh.textContent = "Refresh Signal";
  }
}

function renderSignal(data) {
  const kind = signalClass(data.signal);
  const color = signalColor(data.signal);
  els.signal.textContent = data.signal;
  els.signal.className = kind;
  els.confidence.textContent = `${data.confidence}%`;
  els.ring.style.background = `conic-gradient(${color} ${data.confidence * 3.6}deg, #1b1f23 0deg)`;
  els.entry.textContent = formatPrice(data.entry);
  els.stop.textContent = formatPrice(data.stop_loss);
  els.target.textContent = formatPrice(data.take_profit);
  els.bestOption.textContent = data.best_option;
  els.bestOption.className = kind;
  els.actionNote.textContent = data.action_note;
  els.targetReturn.textContent = `${data.target_return_pct}%`;
  els.targetReturn.className = kind;
  els.risk.textContent = `${data.risk_pct}%`;
  els.rewardRisk.textContent = data.reward_to_risk ? `${data.reward_to_risk}:1` : "--";
  els.votes.innerHTML = data.votes.map(renderVote).join("");
}

async function loadRecommendations() {
  try {
    const data = await requestJson(`/recommendations?interval=${state.interval}&limit=${state.limit}`);
    renderRecommendations(data);
  } catch (error) {
    els.bestScan.innerHTML = `<strong class="sell">Scan failed</strong><span>${error.message}</span>`;
  }
}

function renderRecommendations(data) {
  if (!data.best) {
    els.bestScan.innerHTML = "<strong>--</strong><span>No scan results</span>";
    els.watchlist.innerHTML = "";
    return;
  }

  const bestKind = signalClass(data.best.signal);
  els.bestScan.innerHTML = `
    <strong class="${bestKind}">${data.best.symbol} ${data.best.best_option}</strong>
    <span>${data.best.confidence}% confidence / ${data.best.target_return_pct}% target</span>
  `;
  els.watchlist.innerHTML = data.results
    .map((item) => {
      if (item.error) {
        return `<div class="watch-row"><strong>${item.symbol}</strong><b class="hold">ERR</b><span>Not available</span></div>`;
      }
      const kind = signalClass(item.signal);
      return `
        <div class="watch-row">
          <strong>${item.symbol}</strong>
          <b class="${kind}">${item.signal}</b>
          <span>${item.confidence}% / ${item.target_return_pct}%</span>
        </div>
      `;
    })
    .join("");
}

function renderVote(vote) {
  const kind = vote.score > 0 ? "buy" : vote.score < 0 ? "sell" : "hold";
  const label = vote.score > 0 ? "Bullish" : vote.score < 0 ? "Bearish" : "Neutral";
  return `
    <div class="vote">
      <strong class="${kind}">${label}</strong>
      <small>${vote.name.replaceAll("_", " ")}: ${vote.reason}</small>
      <b class="${kind}">${vote.score > 0 ? "+" : ""}${vote.score}</b>
    </div>
  `;
}

function renderBacktest(data) {
  els.accuracy.textContent = `${data.accuracy}%`;
  els.trades.textContent = data.trades;
  els.averageReturn.textContent = `${data.average_return_pct}%`;
}

function renderChart(candles) {
  if (!candles.length) return;

  const width = 900;
  const height = 360;
  const pad = 34;
  const closes = candles.map((candle) => Number(candle.close));
  const min = Math.min(...closes);
  const max = Math.max(...closes);
  const span = max - min || 1;
  const points = closes.map((close, index) => {
    const x = pad + (index / Math.max(closes.length - 1, 1)) * (width - pad * 2);
    const y = height - pad - ((close - min) / span) * (height - pad * 2);
    return [x, y];
  });
  const path = points.map(([x, y], index) => `${index === 0 ? "M" : "L"} ${x.toFixed(2)} ${y.toFixed(2)}`).join(" ");
  const area = `${path} L ${width - pad} ${height - pad} L ${pad} ${height - pad} Z`;
  const up = closes.at(-1) >= closes[0];
  const stroke = up ? "#4cc38a" : "#ef6b5b";
  const grid = [0.25, 0.5, 0.75].map((f) => pad + f * (height - pad * 2));

  els.chart.setAttribute("viewBox", `0 0 ${width} ${height}`);
  els.chart.innerHTML = `
    <defs>
      <linearGradient id="chartFill" x1="0" x2="0" y1="0" y2="1">
        <stop offset="0%" stop-color="${stroke}" stop-opacity="0.22"></stop>
        <stop offset="100%" stop-color="${stroke}" stop-opacity="0"></stop>
      </linearGradient>
    </defs>
    ${grid.map((y) => `<line x1="${pad}" y1="${y}" x2="${width - pad}" y2="${y}" stroke="rgba(231,236,240,0.06)" stroke-dasharray="3 5"></line>`).join("")}
    <line x1="${pad}" y1="${height - pad}" x2="${width - pad}" y2="${height - pad}" stroke="rgba(231,236,240,0.14)"></line>
    <path d="${area}" fill="url(#chartFill)"></path>
    <path d="${path}" fill="none" stroke="${stroke}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"></path>
    <circle cx="${points.at(-1)[0]}" cy="${points.at(-1)[1]}" r="5" fill="${stroke}" stroke="#15181b" stroke-width="3"></circle>
    <text x="${pad}" y="22" fill="#8a939b" font-size="13" font-family="Geist Mono, monospace">${formatPrice(max)}</text>
    <text x="${pad}" y="${height - 8}" fill="#8a939b" font-size="13" font-family="Geist Mono, monospace">${formatPrice(min)}</text>
  `;
  els.chartMeta.textContent = `${state.symbol} ${state.interval} close price`;
}

els.refresh.addEventListener("click", refreshDashboard);
els.symbol.addEventListener("keydown", (event) => {
  if (event.key === "Enter") refreshDashboard();
});

checkHealth();
refreshDashboard();
