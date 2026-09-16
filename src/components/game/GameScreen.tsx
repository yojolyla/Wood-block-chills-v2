import { useEffect, useState } from "react";
import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";
import {
  PLAY_PRODUCT_IDS,
  finishGooglePlayPurchase,
  isGooglePlayBillingAvailable,
  launchGooglePlayPurchase,
  onGooglePlayPurchaseUpdated,
  queryGooglePlayProducts,
  restoreGooglePlayPurchases,
} from "../../lib/googlePlayBilling";
import {
  hasProcessedPurchaseToken,
  markPurchaseTokenProcessed,
} from "../../lib/purchaseLedger"; // WBC_FIX_GAME_BILLING_IMPORTS_V1
import KeyShop from "../KeyShop";
import StoryGameFlow from "../story/StoryGameFlow";
import WoodBlockGame from "./woodblock/WoodBlockGame";

type Props = {
  onReturnToLibrary: () => void;
};

export default function GameScreen({ onReturnToLibrary }: Props) { // WBC_REAL_PLAY_PURCHASES_V2
  const [adsRemoved, setAdsRemoved] = useState(() => hasRemoveAdsEntitlement()); // WBC_REMOVE_ADS_V1
  useEffect(() => subscribeEntitlementsChanged(() => setAdsRemoved(hasRemoveAdsEntitlement())), []);
  useEffect(() => {
    if (!isGooglePlayBillingAvailable()) return;

    let removeListener: (() => Promise<void>) | undefined;
    let alive = true;

    void (async () => {
      try {
        await queryGooglePlayProducts();

        const restored = await restoreGooglePlayPurchases();
        if (
          restored.purchases.some(
            (purchase) =>
              purchase.productId === PLAY_PRODUCT_IDS.removeAds &&
              purchase.status === "purchased",
          )
        ) {
          setRemoveAdsEntitlement(true);
          if (alive) setAdsRemoved(true);
        }

        const handle = await onGooglePlayPurchaseUpdated(async (event) => {
          if (
            !alive ||
            event.status !== "purchased" ||
            event.productId !== PLAY_PRODUCT_IDS.removeAds ||
            !event.purchaseToken
          ) {
            return;
          }

          if (hasProcessedPurchaseToken(event.purchaseToken)) {
            setRemoveAdsEntitlement(true);
            setAdsRemoved(true);
            return;
          }

          try {
            if (!event.acknowledged) {
              await finishGooglePlayPurchase(
                PLAY_PRODUCT_IDS.removeAds,
                event.purchaseToken,
              );
            }

            setRemoveAdsEntitlement(true);
            setAdsRemoved(true);
            markPurchaseTokenProcessed(event.purchaseToken);
          } catch (error) {
            console.error("[WBC Billing] remove-ads finish failed", error);
          }
        });

        removeListener = handle.remove;
      } catch (error) {
        console.error("[WBC Billing] remove-ads init failed", error);
      }
    })();

    return () => {
      alive = false;
      if (removeListener) void removeListener();
    };
  }, []);

  const handleRemoveAdsPurchase = async () => {
    if (adsRemoved) return;

    if (!isGooglePlayBillingAvailable()) {
      console.info("[WBC Billing] Purchases are available in the Android app.");
      return;
    }

    try {
      await launchGooglePlayPurchase(PLAY_PRODUCT_IDS.removeAds);
    } catch (error) {
      console.error("[WBC Billing] remove-ads launch failed", error);
    }
  };

  const [shopOpen, setShopOpen] = useState(false); // WBC_GAME_TO_KEY_SHOP_V3
  return (
    <StoryGameFlow onEndingExplore={onReturnToLibrary}>
      {({ onAllClear, gameVisible, storyThumbnailChapterId, onStoryThumbnailClick }) => (
        <>
          {import.meta.env.DEV && (
            <button onClick={onAllClear}>
              TEST ALL CLEAR
            </button>
          )}

          {!adsRemoved && (
            <button
              type="button"
              className="wbc-game-remove-ads"
              onClick={handleRemoveAdsPurchase}
              aria-label="Remove ads forever for $4.99"
            >
              <span>NO ADS</span>
              <strong>$4.99</strong>
            </button>
          )}

          {adsRemoved && (
            <div className="wbc-game-ad-free-badge" aria-label="Ads removed">
              AD-FREE ✓
            </div>
          )}


        {gameVisible && !shopOpen && (
          <button
            type="button"
              className="wbc-game-key-shop" // WBC_GAME_CENTER_SLIM_FRAMES_V1
            aria-label="Open Key Shop"
            onClick={() => setShopOpen(true)}
            style={{
              position: "fixed",
              right: 14,
              bottom: 14,
              zIndex: 12500,
              padding: "10px 15px",
              border: "1px solid rgba(220, 178, 111, .72)",
              borderRadius: 999,
              background: "rgba(35, 18, 12, .9)",
              color: "#f3dfb8",
              fontFamily: 'Georgia, "Times New Roman", serif',
              fontWeight: 700,
              letterSpacing: ".04em",
              boxShadow: "0 8px 24px rgba(0,0,0,.35)",
              cursor: "pointer",
            }}
          >
            KEY SHOP
          </button>
        )}

        <div
          style={{
            opacity: gameVisible ? 1 : 0,
            transition: "opacity 720ms cubic-bezier(.22,.61,.36,1)",
            pointerEvents: gameVisible && !shopOpen ? "auto" : "none",
          }}
        >
          <WoodBlockGame
            onAllClear={onAllClear}
            storyThumbnailChapterId={storyThumbnailChapterId}
            onStoryThumbnailClick={onStoryThumbnailClick}
            onResetToLibrary={onReturnToLibrary}
          />
        </div>

        {shopOpen && (
          <div style={{ position: "fixed", inset: 0, zIndex: 14000 }}>
            <KeyShop onBack={() => setShopOpen(false)} />
          </div>
        )}
        </>
      )}
    </StoryGameFlow>
  );
}
