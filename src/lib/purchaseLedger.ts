const LEDGER_KEY = "wbc-play-processed-purchase-tokens-v1";

function readTokens(): Set<string> {
  try {
    const raw = localStorage.getItem(LEDGER_KEY);
    if (!raw) return new Set();
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return new Set();
    return new Set(parsed.filter((v): v is string => typeof v === "string"));
  } catch {
    return new Set();
  }
}

function writeTokens(tokens: Set<string>) {
  localStorage.setItem(LEDGER_KEY, JSON.stringify([...tokens]));
}

export function hasProcessedPurchaseToken(token: string) {
  return readTokens().has(token);
}

export function markPurchaseTokenProcessed(token: string) {
  const tokens = readTokens();
  tokens.add(token);
  writeTokens(tokens);
}
