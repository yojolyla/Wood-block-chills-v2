package com.yojolyla.woodblockchills;

import androidx.annotation.NonNull;

import com.android.billingclient.api.AcknowledgePurchaseParams;
import com.android.billingclient.api.BillingClient;
import com.android.billingclient.api.BillingClientStateListener;
import com.android.billingclient.api.BillingFlowParams;
import com.android.billingclient.api.BillingResult;
import com.android.billingclient.api.ConsumeParams;
import com.android.billingclient.api.PendingPurchasesParams;
import com.android.billingclient.api.ProductDetails;
import com.android.billingclient.api.Purchase;
import com.android.billingclient.api.PurchasesUpdatedListener;
import com.android.billingclient.api.QueryProductDetailsParams;
import com.android.billingclient.api.QueryPurchasesParams;

import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@CapacitorPlugin(name = "WbcBilling")
public class BillingPlugin extends Plugin implements PurchasesUpdatedListener {

    private BillingClient billingClient;
    private final Map<String, ProductDetails> productDetailsById = new HashMap<>();

    private static final String[] PRODUCT_IDS = new String[] {
        "story_key_blossom_1",
        "story_key_luna_3",
        "story_fragment_bundle_3",
        "remove_ads_forever"
    };

    @Override
    public void load() {
        billingClient = BillingClient.newBuilder(getContext())
            .setListener(this)
            .enablePendingPurchases(
                PendingPurchasesParams.newBuilder()
                    .enableOneTimeProducts()
                    .build()
            )
            .build();

        connectIfNeeded(null);
    }

    private void connectIfNeeded(PluginCall call) {
        if (billingClient != null && billingClient.isReady()) {
            if (call != null) {
                JSObject ret = new JSObject();
                ret.put("ready", true);
                call.resolve(ret);
            }
            return;
        }

        billingClient.startConnection(new BillingClientStateListener() {
            @Override
            public void onBillingSetupFinished(@NonNull BillingResult billingResult) {
                if (call != null) {
                    if (billingResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {
                        JSObject ret = new JSObject();
                        ret.put("ready", true);
                        call.resolve(ret);
                    } else {
                        call.reject(
                            "Billing setup failed: " + billingResult.getDebugMessage(),
                            String.valueOf(billingResult.getResponseCode())
                        );
                    }
                }
            }

            @Override
            public void onBillingServiceDisconnected() {
                JSObject data = new JSObject();
                data.put("ready", false);
                notifyListeners("billingDisconnected", data);
            }
        });
    }

    @PluginMethod
    public void connect(PluginCall call) {
        connectIfNeeded(call);
    }

    @PluginMethod
    public void queryProducts(PluginCall call) {
        if (!billingClient.isReady()) {
            call.reject("Billing is not connected");
            return;
        }

        List<QueryProductDetailsParams.Product> products = new ArrayList<>();
        for (String id : PRODUCT_IDS) {
            products.add(
                QueryProductDetailsParams.Product.newBuilder()
                    .setProductId(id)
                    .setProductType(BillingClient.ProductType.INAPP)
                    .build()
            );
        }

        QueryProductDetailsParams params = QueryProductDetailsParams.newBuilder()
            .setProductList(products)
            .build();

        billingClient.queryProductDetailsAsync(params, (billingResult, queryResult) -> {
            if (billingResult.getResponseCode() != BillingClient.BillingResponseCode.OK) {
                call.reject(
                    "Product query failed: " + billingResult.getDebugMessage(),
                    String.valueOf(billingResult.getResponseCode())
                );
                return;
            }

            productDetailsById.clear();
            JSArray result = new JSArray();

            for (ProductDetails details : queryResult.getProductDetailsList()) {
                productDetailsById.put(details.getProductId(), details);

                JSObject item = new JSObject();
                item.put("productId", details.getProductId());
                item.put("title", details.getTitle());
                item.put("description", details.getDescription());

                ProductDetails.OneTimePurchaseOfferDetails offer =
                    details.getOneTimePurchaseOfferDetails();

                if (offer != null) {
                    item.put("formattedPrice", offer.getFormattedPrice());
                    item.put("priceAmountMicros", offer.getPriceAmountMicros());
                    item.put("priceCurrencyCode", offer.getPriceCurrencyCode());
                }

                result.put(item);
            }

            JSObject ret = new JSObject();
            ret.put("products", result);
            call.resolve(ret);
        });
    }

    @PluginMethod
    public void purchase(PluginCall call) {
        String productId = call.getString("productId");
        if (productId == null || productId.isEmpty()) {
            call.reject("productId is required");
            return;
        }

        if (!billingClient.isReady()) {
            call.reject("Billing is not connected");
            return;
        }

        ProductDetails details = productDetailsById.get(productId);
        if (details == null) {
            call.reject("Product details not loaded. Call queryProducts() first.");
            return;
        }

        BillingFlowParams.ProductDetailsParams productParams =
            BillingFlowParams.ProductDetailsParams.newBuilder()
                .setProductDetails(details)
                .build();

        BillingFlowParams flowParams = BillingFlowParams.newBuilder()
            .setProductDetailsParamsList(Collections.singletonList(productParams))
            .build();

        BillingResult launchResult =
            billingClient.launchBillingFlow(getActivity(), flowParams);

        if (launchResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {
            JSObject ret = new JSObject();
            ret.put("launched", true);
            ret.put("productId", productId);
            call.resolve(ret);
        } else {
            call.reject(
                "Unable to launch billing flow: " + launchResult.getDebugMessage(),
                String.valueOf(launchResult.getResponseCode())
            );
        }
    }

    @PluginMethod
    public void restorePurchases(PluginCall call) {
        if (!billingClient.isReady()) {
            call.reject("Billing is not connected");
            return;
        }

        QueryPurchasesParams params = QueryPurchasesParams.newBuilder()
            .setProductType(BillingClient.ProductType.INAPP)
            .build();

        billingClient.queryPurchasesAsync(params, (billingResult, purchases) -> {
            if (billingResult.getResponseCode() != BillingClient.BillingResponseCode.OK) {
                call.reject(
                    "Restore failed: " + billingResult.getDebugMessage(),
                    String.valueOf(billingResult.getResponseCode())
                );
                return;
            }

            JSArray arr = new JSArray();
            for (Purchase purchase : purchases) {
                if (purchase.getPurchaseState() != Purchase.PurchaseState.PURCHASED) {
                    continue;
                }
                arr.put(purchaseToJs(purchase));
            }

            JSObject ret = new JSObject();
            ret.put("purchases", arr);
            call.resolve(ret);
        });
    }

    @Override
    public void onPurchasesUpdated(
        @NonNull BillingResult billingResult,
        List<Purchase> purchases
    ) {
        int code = billingResult.getResponseCode();

        if (code == BillingClient.BillingResponseCode.USER_CANCELED) {
            JSObject event = new JSObject();
            event.put("status", "cancelled");
            notifyListeners("purchaseUpdated", event);
            return;
        }

        if (code != BillingClient.BillingResponseCode.OK || purchases == null) {
            JSObject event = new JSObject();
            event.put("status", "error");
            event.put("responseCode", code);
            event.put("message", billingResult.getDebugMessage());
            notifyListeners("purchaseUpdated", event);
            return;
        }

        for (Purchase purchase : purchases) {
            emitPurchaseState(purchase);
        }
    }

    private void emitPurchaseState(Purchase purchase) {
        JSObject event = purchaseToJs(purchase);

        if (purchase.getPurchaseState() == Purchase.PurchaseState.PENDING) {
            event.put("status", "pending");
            notifyListeners("purchaseUpdated", event);
            return;
        }

        if (purchase.getPurchaseState() != Purchase.PurchaseState.PURCHASED) {
            event.put("status", "unspecified");
            notifyListeners("purchaseUpdated", event);
            return;
        }

        event.put("status", "purchased");
        notifyListeners("purchaseUpdated", event);
    }

    @PluginMethod
    public void finishPurchase(PluginCall call) {
        String productId = call.getString("productId");
        String purchaseToken = call.getString("purchaseToken");

        if (productId == null || purchaseToken == null) {
            call.reject("productId and purchaseToken are required");
            return;
        }

        boolean consumable =
            productId.equals("story_key_blossom_1")
            || productId.equals("story_key_luna_3")
            || productId.equals("story_fragment_bundle_3");

        if (consumable) {
            ConsumeParams params = ConsumeParams.newBuilder()
                .setPurchaseToken(purchaseToken)
                .build();

            billingClient.consumeAsync(params, (billingResult, token) -> {
                if (billingResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {
                    JSObject ret = new JSObject();
                    ret.put("finished", true);
                    ret.put("kind", "consumed");
                    ret.put("purchaseToken", token);
                    call.resolve(ret);
                } else {
                    call.reject(
                        "Consume failed: " + billingResult.getDebugMessage(),
                        String.valueOf(billingResult.getResponseCode())
                    );
                }
            });
            return;
        }

        AcknowledgePurchaseParams params = AcknowledgePurchaseParams.newBuilder()
            .setPurchaseToken(purchaseToken)
            .build();

        billingClient.acknowledgePurchase(params, billingResult -> {
            if (billingResult.getResponseCode() == BillingClient.BillingResponseCode.OK) {
                JSObject ret = new JSObject();
                ret.put("finished", true);
                ret.put("kind", "acknowledged");
                call.resolve(ret);
            } else {
                call.reject(
                    "Acknowledge failed: " + billingResult.getDebugMessage(),
                    String.valueOf(billingResult.getResponseCode())
                );
            }
        });
    }

    private JSObject purchaseToJs(Purchase purchase) {
        JSObject obj = new JSObject();
        obj.put("purchaseToken", purchase.getPurchaseToken());
        obj.put("acknowledged", purchase.isAcknowledged());
        obj.put("purchaseTime", purchase.getPurchaseTime());

        JSArray products = new JSArray();
        for (String product : purchase.getProducts()) {
            products.put(product);
        }
        obj.put("products", products);

        if (!purchase.getProducts().isEmpty()) {
            obj.put("productId", purchase.getProducts().get(0));
        }

        return obj;
    }
}
