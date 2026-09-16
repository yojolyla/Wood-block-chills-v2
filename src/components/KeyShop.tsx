import { useEffect, useState } from "react";
import {
  PLAY_PRODUCT_IDS,
  finishGooglePlayPurchase,
  isGooglePlayBillingAvailable,
  launchGooglePlayPurchase,
  onGooglePlayPurchaseUpdated,
  queryGooglePlayProducts,
} from "../lib/googlePlayBilling";
import {
  hasProcessedPurchaseToken,
  markPurchaseTokenProcessed,
} from "../lib/purchaseLedger";
import keyShopImage from "../assets/Key_shop.PNG";

type Props = {
  onBack: () => void;
};

const BLOSSOM_KEY = "wbc-wallet-blossom-keys";
const LUNA_KEY = "wbc-wallet-luna-keys";
const FRAGMENT_KEY = "wbc-wallet-fragments";

function readCount(key: string) {
  const n = Number(localStorage.getItem(key));
  return Number.isFinite(n) && n >= 0 ? Math.floor(n) : 0;
}

export default function KeyShop({ onBack }: Props) { // WBC_REAL_PLAY_PURCHASES_V2
  const [blossomKeys, setBlossomKeys] = useState(() => readCount(BLOSSOM_KEY));
  const [lunaKeys, setLunaKeys] = useState(() => readCount(LUNA_KEY));
  const [fragments, setFragments] = useState(() => readCount(FRAGMENT_KEY));

  useEffect(() => localStorage.setItem(BLOSSOM_KEY, String(blossomKeys)), [blossomKeys]);
  useEffect(() => localStorage.setItem(LUNA_KEY, String(lunaKeys)), [lunaKeys]);
  useEffect(() => localStorage.setItem(FRAGMENT_KEY, String(fragments)), [fragments]);
  const [purchaseMessage, setPurchaseMessage] = useState("");

  useEffect(() => {
    if (!isGooglePlayBillingAvailable()) return;

    let removeListener: (() => Promise<void>) | undefined;
    let alive = true;

    void (async () => {
      try {
        await queryGooglePlayProducts();

        const handle = await onGooglePlayPurchaseUpdated(async (event) => {
          if (!alive) return;

          if (event.status === "pending") {
            setPurchaseMessage("PAYMENT PENDING");
            return;
          }

          if (event.status === "cancelled") {
            setPurchaseMessage("");
            return;
          }

          if (event.status !== "purchased" || !event.productId || !event.purchaseToken) {
            if (event.status === "error") setPurchaseMessage("PURCHASE ERROR");
            return;
          }

          if (hasProcessedPurchaseToken(event.purchaseToken)) return;

          try {
            await finishGooglePlayPurchase(event.productId, event.purchaseToken);

            if (event.productId === PLAY_PRODUCT_IDS.blossom) {
              setBlossomKeys((v) => v + 1);
            } else if (event.productId === PLAY_PRODUCT_IDS.luna) {
              setLunaKeys((v) => v + 3);
            } else if (event.productId === PLAY_PRODUCT_IDS.fragments) {
              setFragments((v) => v + 3);
            } else {
              return;
            }

            markPurchaseTokenProcessed(event.purchaseToken);
            setPurchaseMessage("PURCHASE COMPLETE");
          } catch (error) {
            console.error("[WBC Billing] finish/grant failed", error);
            setPurchaseMessage("PURCHASE ERROR");
          }
        });

        removeListener = handle.remove;
      } catch (error) {
        console.error("[WBC Billing] Key Shop init failed", error);
        if (alive) setPurchaseMessage("STORE UNAVAILABLE");
      }
    })();

    return () => {
      alive = false;
      if (removeListener) void removeListener();
    };
  }, []);

  const buyProduct = async (
    productId:
      | typeof PLAY_PRODUCT_IDS.blossom
      | typeof PLAY_PRODUCT_IDS.luna
      | typeof PLAY_PRODUCT_IDS.fragments,
  ) => {
    // WBC_STORY_ECONOMY_TEMP_LOCK_V1
    setPurchaseMessage("COMING SOON");
    return;

    if (!isGooglePlayBillingAvailable()) {
      setPurchaseMessage("ANDROID PURCHASE ONLY");
      return;
    }

    try {
      setPurchaseMessage("OPENING GOOGLE PLAY…");
      await launchGooglePlayPurchase(productId);
    } catch (error) {
      console.error("[WBC Billing] launch failed", error);
      setPurchaseMessage("STORE UNAVAILABLE");
    }
  };

  const forgeBlossomKey = () => {
    if (fragments < 5) return;
    setFragments((v) => v - 5);
    setBlossomKeys((v) => v + 1);
  };

  return (
    <div className="key-shop-screen">
      <div className="key-shop-wrap">
        <img src={keyShopImage} alt="Key Shop" className="key-shop-image" draggable={false} />

        <button type="button" className="key-shop-hotspot key-shop-back" aria-label="Back to Story Library" onClick={onBack} />
        <button type="button" className="key-shop-hotspot key-shop-buy-blossom" aria-label="Buy Blossom Key" onClick={() => void buyProduct(PLAY_PRODUCT_IDS.blossom)} />
        <button type="button" className="key-shop-hotspot key-shop-buy-luna" aria-label="Buy Luna Key" onClick={() => void buyProduct(PLAY_PRODUCT_IDS.luna)} />
        <button type="button" className="key-shop-hotspot key-shop-buy-fragments" aria-label="Buy 3 Key Fragments" onClick={() => void buyProduct(PLAY_PRODUCT_IDS.fragments)} />

        <div className="key-shop-count key-shop-count-blossom">{blossomKeys}</div>
        <div className="key-shop-count key-shop-count-luna">{lunaKeys}</div>
        <div className="key-shop-count key-shop-count-fragments">{fragments}</div>
        <div className="key-shop-count key-shop-count-progress">{fragments} / 5</div>

        <button
          type="button"
          className="key-shop-forge-button"
          disabled={true} // WBC_STORY_ECONOMY_TEMP_LOCK_V1
          onClick={forgeBlossomKey}
        >
          {"COMING SOON"}
        </button>

        {purchaseMessage && <div className="key-shop-dev-note">{purchaseMessage}</div>}
      </div>
    </div>
  );
}
