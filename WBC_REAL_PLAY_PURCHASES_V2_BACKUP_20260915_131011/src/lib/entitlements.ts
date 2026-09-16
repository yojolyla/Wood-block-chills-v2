const REMOVE_ADS_KEY = "wbc-entitlement-remove-ads";

export function hasRemoveAdsEntitlement() {
  return localStorage.getItem(REMOVE_ADS_KEY) === "1";
}

export function setRemoveAdsEntitlement(enabled: boolean) {
  localStorage.setItem(REMOVE_ADS_KEY, enabled ? "1" : "0");
  window.dispatchEvent(new Event("wbc-entitlements-changed"));
}

export function subscribeEntitlementsChanged(listener: () => void) {
  window.addEventListener("wbc-entitlements-changed", listener);
  return () => window.removeEventListener("wbc-entitlements-changed", listener);
}
