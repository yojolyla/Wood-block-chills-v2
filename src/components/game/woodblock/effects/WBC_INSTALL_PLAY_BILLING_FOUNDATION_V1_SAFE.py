from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
GRADLE = ROOT / "android/app/build.gradle"
MAIN = ROOT / "android/app/src/main/java/com/yojolyla/woodblockchills/MainActivity.java"
PLUGIN = ROOT / "android/app/src/main/java/com/yojolyla/woodblockchills/BillingPlugin.java"
TS = ROOT / "src/lib/googlePlayBilling.ts"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (GRADLE, MAIN):
    if not p.exists():
        stop("Missing required file: " + str(p))

gradle = GRADLE.read_text(encoding="utf-8")
main = MAIN.read_text(encoding="utf-8")

if 'implementation "com.android.billingclient:billing:9.1.0"' in gradle:
    stop("Google Play Billing 9.1.0 already appears installed")

if "public class MainActivity extends BridgeActivity {}" not in main:
    stop("MainActivity.java differs from the verified Capacitor state")

if PLUGIN.exists() or TS.exists():
    stop("BillingPlugin.java or googlePlayBilling.ts already exists")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_PLAY_BILLING_FOUNDATION_V1_BACKUP_{stamp}"

for src in (GRADLE, MAIN):
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

gradle_new = gradle.replace(
    'implementation project(\':capacitor-android\')',
    'implementation project(\':capacitor-android\')\n    implementation "com.android.billingclient:billing:9.1.0"',
    1,
)

main_new = 'package com.yojolyla.woodblockchills;\n\nimport android.os.Bundle;\nimport com.getcapacitor.BridgeActivity;\n\npublic class MainActivity extends BridgeActivity {\n    @Override\n    public void onCreate(Bundle savedInstanceState) {\n        registerPlugin(BillingPlugin.class);\n        super.onCreate(savedInstanceState);\n    }\n}\n'
plugin_java = 'package com.yojolyla.woodblockchills;\n\nimport androidx.annotation.NonNull;\n\nimport com.android.billingclient.api.AcknowledgePurchaseParams;\nimport com.android.billingclient.api.BillingClient;\nimport com.android.billingclient.api.BillingClientStateListener;\nimport com.android.billingclient.api.BillingFlowParams;\nimport com.android.billingclient.api.BillingResult;\nimport com.android.billingclient.api.ConsumeParams;\nimport com.android.billingclient.api.PendingPurchasesParams;\nimport com.android.billingclient.api.ProductDetails;\nimport com.android.billingclient.api.Purchase;\nimport com.android.billingclient.api.PurchasesUpdatedListener;\nimport com.android.billingclient.api.QueryProductDetailsParams;\nimport com.android.billingclient.api.QueryPurchasesParams;\n\nimport com.getcapacitor.JSArray;\nimport com.getcapacitor.JSObject;\nimport com.getcapacitor.Plugin;\nimport com.getcapacitor.PluginCall;\nimport com.getcapacitor.PluginMethod;\nimport com.getcapacitor.annotation.CapacitorPlugin;\n\nimport java.util.ArrayList;\nimport java.util.Collections;\nimport java.util.HashMap;\nimport java.util.List;\nimport java.util.Map;\n\n@CapacitorPlugin(name = "WbcBilling")\npublic class BillingPlugin extends Plugin implements PurchasesUpdatedListener {\n\n    private BillingClient billingClient;\n    private final Map<String, ProductDetails> productDetailsById = new HashMap<>();\n\n    private static final String[] PRODUCT_IDS = new String[] {\n        "story_key_blossom_1",\n        "story_key_luna_3",\n        "story_fragment_bundle_3",\n        "remove_ads_forever"\n    };\n\n    @Override\n    public void load() {\n        billingClient = BillingClient.newBuilder(getContext())\n            .setListener(this)\n            .enablePendingPurchases(\n                PendingPurchasesParams.newBuilder()\n                    .enableOneTimeProducts()\n                    .build()\n            )\n            .build();\n\n        connectIfNeeded(null);\n    }\n\n    private void connectIfNeeded(PluginCall call) {\n        if (billingClient != null && billingClient.isReady()) {\n            if (call != null) {\n                JSObject ret = new JSObject();\n                ret.put("ready", true);\n                call.resolve(ret);\n            }\n            return;\n        }\n\n        billingClient.startConnection(new BillingClientStateListener() {\n            @Override\n            public void onBillingSetupFinished(@NonNull BillingResult billingResult) {\n                if (call != null) {\n                    if (billingResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {\n                        JSObject ret = new JSObject();\n                        ret.put("ready", true);\n                        call.resolve(ret);\n                    } else {\n                        call.reject(\n                            "Billing setup failed: " + billingResult.getDebugMessage(),\n                            String.valueOf(billingResult.getResponseCode())\n                        );\n                    }\n                }\n            }\n\n            @Override\n            public void onBillingServiceDisconnected() {\n                JSObject data = new JSObject();\n                data.put("ready", false);\n                notifyListeners("billingDisconnected", data);\n            }\n        });\n    }\n\n    @PluginMethod\n    public void connect(PluginCall call) {\n        connectIfNeeded(call);\n    }\n\n    @PluginMethod\n    public void queryProducts(PluginCall call) {\n        if (!billingClient.isReady()) {\n            call.reject("Billing is not connected");\n            return;\n        }\n\n        List<QueryProductDetailsParams.Product> products = new ArrayList<>();\n        for (String id : PRODUCT_IDS) {\n            products.add(\n                QueryProductDetailsParams.Product.newBuilder()\n                    .setProductId(id)\n                    .setProductType(BillingClient.ProductType.INAPP)\n                    .build()\n            );\n        }\n\n        QueryProductDetailsParams params = QueryProductDetailsParams.newBuilder()\n            .setProductList(products)\n            .build();\n\n        billingClient.queryProductDetailsAsync(params, (billingResult, queryResult) -> {\n            if (billingResult.getResponseCode() != BillingClient.BillingResponseCode.OK) {\n                call.reject(\n                    "Product query failed: " + billingResult.getDebugMessage(),\n                    String.valueOf(billingResult.getResponseCode())\n                );\n                return;\n            }\n\n            productDetailsById.clear();\n            JSArray result = new JSArray();\n\n            for (ProductDetails details : queryResult.getProductDetailsList()) {\n                productDetailsById.put(details.getProductId(), details);\n\n                JSObject item = new JSObject();\n                item.put("productId", details.getProductId());\n                item.put("title", details.getTitle());\n                item.put("description", details.getDescription());\n\n                ProductDetails.OneTimePurchaseOfferDetails offer =\n                    details.getOneTimePurchaseOfferDetails();\n\n                if (offer != null) {\n                    item.put("formattedPrice", offer.getFormattedPrice());\n                    item.put("priceAmountMicros", offer.getPriceAmountMicros());\n                    item.put("priceCurrencyCode", offer.getPriceCurrencyCode());\n                }\n\n                result.put(item);\n            }\n\n            JSObject ret = new JSObject();\n            ret.put("products", result);\n            call.resolve(ret);\n        });\n    }\n\n    @PluginMethod\n    public void purchase(PluginCall call) {\n        String productId = call.getString("productId");\n        if (productId == null || productId.isEmpty()) {\n            call.reject("productId is required");\n            return;\n        }\n\n        if (!billingClient.isReady()) {\n            call.reject("Billing is not connected");\n            return;\n        }\n\n        ProductDetails details = productDetailsById.get(productId);\n        if (details == null) {\n            call.reject("Product details not loaded. Call queryProducts() first.");\n            return;\n        }\n\n        BillingFlowParams.ProductDetailsParams productParams =\n            BillingFlowParams.ProductDetailsParams.newBuilder()\n                .setProductDetails(details)\n                .build();\n\n        BillingFlowParams flowParams = BillingFlowParams.newBuilder()\n            .setProductDetailsParamsList(Collections.singletonList(productParams))\n            .build();\n\n        BillingResult launchResult =\n            billingClient.launchBillingFlow(getActivity(), flowParams);\n\n        if (launchResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {\n            JSObject ret = new JSObject();\n            ret.put("launched", true);\n            ret.put("productId", productId);\n            call.resolve(ret);\n        } else {\n            call.reject(\n                "Unable to launch billing flow: " + launchResult.getDebugMessage(),\n                String.valueOf(launchResult.getResponseCode())\n            );\n        }\n    }\n\n    @PluginMethod\n    public void restorePurchases(PluginCall call) {\n        if (!billingClient.isReady()) {\n            call.reject("Billing is not connected");\n            return;\n        }\n\n        QueryPurchasesParams params = QueryPurchasesParams.newBuilder()\n            .setProductType(BillingClient.ProductType.INAPP)\n            .build();\n\n        billingClient.queryPurchasesAsync(params, (billingResult, purchases) -> {\n            if (billingResult.getResponseCode() != BillingClient.BillingResponseCode.OK) {\n                call.reject(\n                    "Restore failed: " + billingResult.getDebugMessage(),\n                    String.valueOf(billingResult.getResponseCode())\n                );\n                return;\n            }\n\n            JSArray arr = new JSArray();\n            for (Purchase purchase : purchases) {\n                if (purchase.getPurchaseState() != Purchase.PurchaseState.PURCHASED) {\n                    continue;\n                }\n                arr.put(purchaseToJs(purchase));\n            }\n\n            JSObject ret = new JSObject();\n            ret.put("purchases", arr);\n            call.resolve(ret);\n        });\n    }\n\n    @Override\n    public void onPurchasesUpdated(\n        @NonNull BillingResult billingResult,\n        List<Purchase> purchases\n    ) {\n        int code = billingResult.getResponseCode();\n\n        if (code == BillingClient.BillingResponseCode.USER_CANCELED) {\n            JSObject event = new JSObject();\n            event.put("status", "cancelled");\n            notifyListeners("purchaseUpdated", event);\n            return;\n        }\n\n        if (code != BillingClient.BillingResponseCode.OK || purchases == null) {\n            JSObject event = new JSObject();\n            event.put("status", "error");\n            event.put("responseCode", code);\n            event.put("message", billingResult.getDebugMessage());\n            notifyListeners("purchaseUpdated", event);\n            return;\n        }\n\n        for (Purchase purchase : purchases) {\n            emitPurchaseState(purchase);\n        }\n    }\n\n    private void emitPurchaseState(Purchase purchase) {\n        JSObject event = purchaseToJs(purchase);\n\n        if (purchase.getPurchaseState() == Purchase.PurchaseState.PENDING) {\n            event.put("status", "pending");\n            notifyListeners("purchaseUpdated", event);\n            return;\n        }\n\n        if (purchase.getPurchaseState() != Purchase.PurchaseState.PURCHASED) {\n            event.put("status", "unspecified");\n            notifyListeners("purchaseUpdated", event);\n            return;\n        }\n\n        event.put("status", "purchased");\n        notifyListeners("purchaseUpdated", event);\n    }\n\n    @PluginMethod\n    public void finishPurchase(PluginCall call) {\n        String productId = call.getString("productId");\n        String purchaseToken = call.getString("purchaseToken");\n\n        if (productId == null || purchaseToken == null) {\n            call.reject("productId and purchaseToken are required");\n            return;\n        }\n\n        boolean consumable =\n            productId.equals("story_key_blossom_1")\n            || productId.equals("story_key_luna_3")\n            || productId.equals("story_fragment_bundle_3");\n\n        if (consumable) {\n            ConsumeParams params = ConsumeParams.newBuilder()\n                .setPurchaseToken(purchaseToken)\n                .build();\n\n            billingClient.consumeAsync(params, (billingResult, token) -> {\n                if (billingResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {\n                    JSObject ret = new JSObject();\n                    ret.put("finished", true);\n                    ret.put("kind", "consumed");\n                    ret.put("purchaseToken", token);\n                    call.resolve(ret);\n                } else {\n                    call.reject(\n                        "Consume failed: " + billingResult.getDebugMessage(),\n                        String.valueOf(billingResult.getResponseCode())\n                    );\n                }\n            });\n            return;\n        }\n\n        AcknowledgePurchaseParams params = AcknowledgePurchaseParams.newBuilder()\n            .setPurchaseToken(purchaseToken)\n            .build();\n\n        billingClient.acknowledgePurchase(params, billingResult -> {\n            if (billingResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {\n                JSObject ret = new JSObject();\n                ret.put("finished", true);\n                ret.put("kind", "acknowledged");\n                call.resolve(ret);\n            } else {\n                call.reject(\n                    "Acknowledge failed: " + billingResult.getDebugMessage(),\n                    String.valueOf(billingResult.getResponseCode())\n                );\n            }\n        });\n    }\n\n    private JSObject purchaseToJs(Purchase purchase) {\n        JSObject obj = new JSObject();\n        obj.put("purchaseToken", purchase.getPurchaseToken());\n        obj.put("acknowledged", purchase.isAcknowledged());\n        obj.put("purchaseTime", purchase.getPurchaseTime());\n\n        JSArray products = new JSArray();\n        for (String product : purchase.getProducts()) {\n            products.put(product);\n        }\n        obj.put("products", products);\n\n        if (!purchase.getProducts().isEmpty()) {\n            obj.put("productId", purchase.getProducts().get(0));\n        }\n\n        return obj;\n    }\n}\n'
ts_bridge = 'import { Capacitor, registerPlugin } from "@capacitor/core";\n\nexport const PLAY_PRODUCT_IDS = {\n  blossom: "story_key_blossom_1",\n  luna: "story_key_luna_3",\n  fragments: "story_fragment_bundle_3",\n  removeAds: "remove_ads_forever",\n} as const;\n\nexport type PlayProductId =\n  (typeof PLAY_PRODUCT_IDS)[keyof typeof PLAY_PRODUCT_IDS];\n\nexport type PlayProduct = {\n  productId: PlayProductId;\n  title?: string;\n  description?: string;\n  formattedPrice?: string;\n  priceAmountMicros?: number;\n  priceCurrencyCode?: string;\n};\n\nexport type PurchaseUpdate = {\n  status: "purchased" | "pending" | "cancelled" | "error" | "unspecified";\n  productId?: PlayProductId;\n  products?: PlayProductId[];\n  purchaseToken?: string;\n  acknowledged?: boolean;\n  purchaseTime?: number;\n  responseCode?: number;\n  message?: string;\n};\n\ntype BillingPlugin = {\n  connect(): Promise<{ ready: boolean }>;\n  queryProducts(): Promise<{ products: PlayProduct[] }>;\n  purchase(options: { productId: PlayProductId }): Promise<{\n    launched: boolean;\n    productId: PlayProductId;\n  }>;\n  restorePurchases(): Promise<{ purchases: PurchaseUpdate[] }>;\n  finishPurchase(options: {\n    productId: PlayProductId;\n    purchaseToken: string;\n  }): Promise<{ finished: boolean; kind: "consumed" | "acknowledged" }>;\n  addListener(\n    eventName: "purchaseUpdated",\n    listener: (event: PurchaseUpdate) => void,\n  ): Promise<{ remove: () => Promise<void> }>;\n};\n\nconst WbcBilling = registerPlugin<BillingPlugin>("WbcBilling");\n\nexport function isGooglePlayBillingAvailable() {\n  return Capacitor.isNativePlatform() && Capacitor.getPlatform() === "android";\n}\n\nexport async function connectGooglePlayBilling() {\n  if (!isGooglePlayBillingAvailable()) {\n    throw new Error("Google Play Billing is only available in the Android app.");\n  }\n  return WbcBilling.connect();\n}\n\nexport async function queryGooglePlayProducts() {\n  await connectGooglePlayBilling();\n  return WbcBilling.queryProducts();\n}\n\nexport async function launchGooglePlayPurchase(productId: PlayProductId) {\n  return WbcBilling.purchase({ productId });\n}\n\nexport async function finishGooglePlayPurchase(\n  productId: PlayProductId,\n  purchaseToken: string,\n) {\n  return WbcBilling.finishPurchase({ productId, purchaseToken });\n}\n\nexport async function restoreGooglePlayPurchases() {\n  await connectGooglePlayBilling();\n  return WbcBilling.restorePurchases();\n}\n\nexport function onGooglePlayPurchaseUpdated(\n  listener: (event: PurchaseUpdate) => void,\n) {\n  return WbcBilling.addListener("purchaseUpdated", listener);\n}\n'

try:
    GRADLE.write_text(gradle_new, encoding="utf-8")
    MAIN.write_text(main_new, encoding="utf-8")
    PLUGIN.parent.mkdir(parents=True, exist_ok=True)
    PLUGIN.write_text(plugin_java, encoding="utf-8")
    TS.parent.mkdir(parents=True, exist_ok=True)
    TS.write_text(ts_bridge, encoding="utf-8")

    checks = [
        (GRADLE, 'implementation "com.android.billingclient:billing:9.1.0"'),
        (MAIN, "registerPlugin(BillingPlugin.class);"),
        (PLUGIN, '@CapacitorPlugin(name = "WbcBilling")'),
        (PLUGIN, '"story_key_blossom_1"'),
        (PLUGIN, '"remove_ads_forever"'),
        (TS, 'registerPlugin<BillingPlugin>("WbcBilling")'),
    ]
    for path, token in checks:
        if token not in path.read_text(encoding="utf-8"):
            raise RuntimeError("Verification failed: " + token)

except Exception as exc:
    for src in (GRADLE, MAIN):
        b = backup / src.relative_to(ROOT)
        if b.exists():
            shutil.copy2(b, src)

    for created in (PLUGIN, TS):
        if created.exists():
            created.unlink()

    raise SystemExit("FAILED - previous files restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_PLAY_BILLING_FOUNDATION_V1.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'FILES=[ROOT/"android/app/build.gradle",ROOT/"android/app/src/main/java/com/yojolyla/woodblockchills/MainActivity.java"]\n'
    + 'CREATED=[ROOT/"android/app/src/main/java/com/yojolyla/woodblockchills/BillingPlugin.java",ROOT/"src/lib/googlePlayBilling.ts"]\n'
    + 'for f in FILES:\n'
    + '    b=BACKUP/f.relative_to(ROOT)\n'
    + '    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))\n'
    + '    shutil.copy2(b,f)\n'
    + 'for f in CREATED:\n'
    + '    if f.exists(): f.unlink()\n'
    + 'print("OK - Google Play Billing foundation rolled back")\n',
    encoding="utf-8",
)

print("OK - Google Play Billing 9.1.0 foundation installed")
print("OK - native Capacitor BillingPlugin added")
print("OK - React/TypeScript billing bridge added")
print("OK - 4 product IDs registered")
print("NOTE - purchase buttons are NOT wired yet; this patch only installs the billing foundation")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_PLAY_BILLING_FOUNDATION_V1.py")
