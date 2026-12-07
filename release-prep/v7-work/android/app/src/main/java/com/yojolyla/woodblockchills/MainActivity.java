package com.yojolyla.woodblockchills;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(BillingPlugin.class);
        registerPlugin(HallLeaderboardPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
