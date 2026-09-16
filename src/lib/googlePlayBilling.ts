import { Capacitor, registerPlugin } from "@capacitor/core";

export const PLAY_PRODUCT_IDS = {
  blossom: "story_key_blossom_1",
  luna: "story_key_luna_3",
  fragments: "story_fragment_bundle_3",
  removeAds: "remove_ads_forever",
} as const;

export type PlayProductId =
  (typeof PLAY_PRODUCT_IDS)[keyof typeof PLAY_PRODUCT_IDS];

export type PlayProduct = {
  productId: PlayProductId;
  title?: string;
  description?: string;
  formattedPrice?: string;
  priceAmountMicros?: number;
  priceCurrencyCode?: string;
};

export type PurchaseUpdate = {
  status: "purchased" | "pending" | "cancelled" | "error" | "unspecified";
  productId?: PlayProductId;
  products?: PlayProductId[];
  purchaseToken?: string;
  acknowledged?: boolean;
  purchaseTime?: number;
  responseCode?: number;
  message?: string;
};

type BillingPlugin = {
  connect(): Promise<{ ready: boolean }>;
  queryProducts(): Promise<{ products: PlayProduct[] }>;
  purchase(options: { productId: PlayProductId }): Promise<{
    launched: boolean;
    productId: PlayProductId;
  }>;
  restorePurchases(): Promise<{ purchases: PurchaseUpdate[] }>;
  finishPurchase(options: {
    productId: PlayProductId;
    purchaseToken: string;
  }): Promise<{ finished: boolean; kind: "consumed" | "acknowledged" }>;
  addListener(
    eventName: "purchaseUpdated",
    listener: (event: PurchaseUpdate) => void,
  ): Promise<{ remove: () => Promise<void> }>;
};

const WbcBilling = registerPlugin<BillingPlugin>("WbcBilling");

export function isGooglePlayBillingAvailable() {
  return Capacitor.isNativePlatform() && Capacitor.getPlatform() === "android";
}

export async function connectGooglePlayBilling() {
  if (!isGooglePlayBillingAvailable()) {
    throw new Error("Google Play Billing is only available in the Android app.");
  }
  return WbcBilling.connect();
}

export async function queryGooglePlayProducts() {
  await connectGooglePlayBilling();
  return WbcBilling.queryProducts();
}

export async function launchGooglePlayPurchase(productId: PlayProductId) {
  return WbcBilling.purchase({ productId });
}

export async function finishGooglePlayPurchase(
  productId: PlayProductId,
  purchaseToken: string,
) {
  return WbcBilling.finishPurchase({ productId, purchaseToken });
}

export async function restoreGooglePlayPurchases() {
  await connectGooglePlayBilling();
  return WbcBilling.restorePurchases();
}

export function onGooglePlayPurchaseUpdated(
  listener: (event: PurchaseUpdate) => void,
) {
  return WbcBilling.addListener("purchaseUpdated", listener);
}
