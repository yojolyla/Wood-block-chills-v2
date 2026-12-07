package com.yojolyla.woodblockchills;

import android.net.Uri;
import android.util.Log;
import com.google.android.gms.common.api.ApiException;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.android.gms.games.LeaderboardsClient;
import com.google.android.gms.games.PlayGames;
import com.google.android.gms.games.PageDirection;
import com.google.android.gms.games.leaderboard.LeaderboardScore;
import com.google.android.gms.games.leaderboard.LeaderboardScoreBuffer;
import com.google.android.gms.games.leaderboard.LeaderboardVariant;
import org.json.JSONArray;

@CapacitorPlugin(name = "HallLeaderboard")
public class HallLeaderboardPlugin extends Plugin {
    private static final int PAGE_SIZE = 25;
    private static final int MAX_PAGES = 4;
    private static final int SPAN = LeaderboardVariant.TIME_SPAN_ALL_TIME;
    private static final int COLLECTION = LeaderboardVariant.COLLECTION_PUBLIC;

    @PluginMethod
    public void submitBest(PluginCall call) {
        String rawScore = call.getString("score");
        long score;
        try {
            score = Long.parseLong(rawScore);
        } catch (NumberFormatException error) {
            call.reject("Invalid score");
            return;
        }
        if (score <= 0 || score > 9007199254740991L) {
            call.reject("Invalid score");
            return;
        }
        withClient(call, client -> client.submitScoreImmediate(leaderboardId(), score)
            .addOnSuccessListener(result -> call.resolve())
            .addOnFailureListener(error -> rejectStage(call, "submit", error)));
    }

    @PluginMethod
    public void fetch(PluginCall call) {
        withClient(call, client -> client.loadTopScores(leaderboardId(), SPAN, COLLECTION, PAGE_SIZE, true)
            .addOnSuccessListener(data -> loadPage(call, client, data.get(), new JSONArray(), 1))
            .addOnFailureListener(error -> rejectStage(call, "fetch", error)));
    }

    private interface ClientAction {
        void run(LeaderboardsClient client);
    }

    private String leaderboardId() {
        return getContext().getString(R.string.wbc_leaderboard_id);
    }

    private void withClient(PluginCall call, ClientAction action) {
        getActivity().runOnUiThread(() ->
            PlayGames.getGamesSignInClient(getActivity()).isAuthenticated()
                .addOnSuccessListener(result -> {
                    if (result.isAuthenticated()) {
                        action.run(PlayGames.getLeaderboardsClient(getActivity()));
                        return;
                    }

                    PlayGames.getGamesSignInClient(getActivity()).signIn()
                        .addOnSuccessListener(signInResult -> {
                            if (signInResult.isAuthenticated()) {
                                action.run(PlayGames.getLeaderboardsClient(getActivity()));
                            } else {
                                call.reject("Play Games sign-in was not completed", "UNAVAILABLE");
                            }
                        })
                        .addOnFailureListener(error -> rejectStage(call, "sign-in", error));
                })
                .addOnFailureListener(error -> rejectStage(call, "auth", error))
        );
    }

    private void rejectStage(PluginCall call, String stage, Exception error) {
        String code = error instanceof ApiException
            ? Integer.toString(((ApiException) error).getStatusCode())
            : error.getClass().getSimpleName();
        Log.w("WBC-Hall", stage + " failed (" + code + ")");
        call.reject(stage + " failed", code);
    }

    private void loadPage(PluginCall call, LeaderboardsClient client,
                          LeaderboardsClient.LeaderboardScores page, JSONArray entries, int pageNumber) {
        if (page == null) {
            loadPlayer(call, client, entries);
            return;
        }
        LeaderboardScoreBuffer scores = page.getScores();
        boolean more;
        try {
            for (int index = 0; index < scores.getCount(); index++) {
                LeaderboardScore score = scores.get(index);
                if (score.getRank() > 0 && score.getRank() <= 100) entries.put(publicScore(score));
            }
            more = scores.getCount() >= PAGE_SIZE && pageNumber < MAX_PAGES;
            if (more) {
                client.loadMoreScores(scores, PAGE_SIZE, PageDirection.NEXT)
                    .addOnCompleteListener(next -> {
                        page.release();
                        if (next.isSuccessful() && next.getResult() != null) {
                            loadPage(call, client, next.getResult().get(), entries, pageNumber + 1);
                        } else {
                            loadPlayer(call, client, entries);
                        }
                    });
                return;
            }
        } catch (RuntimeException error) {
            page.release();
            call.reject("Could not read leaderboard", error);
            return;
        }
        page.release();
        loadPlayer(call, client, entries);
    }

    private void loadPlayer(PluginCall call, LeaderboardsClient client, JSONArray entries) {
        JSObject response = new JSObject();
        response.put("entries", entries);
        client.loadCurrentPlayerLeaderboardScore(leaderboardId(), SPAN, COLLECTION)
            .addOnCompleteListener(task -> {
                if (task.isSuccessful() && task.getResult() != null && task.getResult().get() != null) {
                    response.put("player", publicScore(task.getResult().get()));
                } else if (!task.isSuccessful()) {
                    Log.w("WBC-Hall", "player score lookup failed");
                }
                call.resolve(response);
            });
    }

    private JSObject publicScore(LeaderboardScore score) {
        JSObject item = new JSObject();
        item.put("rank", score.getRank());
        item.put("score", score.getRawScore());
        item.put("nickname", score.getScoreHolderDisplayName());
        Uri icon = score.getScoreHolderIconImageUri();
        if (icon != null && ("https".equals(icon.getScheme()) || "content".equals(icon.getScheme()))) {
            item.put("avatarUrl", icon.toString());
        }
        return item;
    }
}
