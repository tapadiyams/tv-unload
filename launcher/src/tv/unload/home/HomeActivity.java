// Authored by: Shubham Tapadiya
// Created: 2026-12-28
// Updated: 2026-12-28
package tv.unload.home;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.ComponentName;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.Outline;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewOutlineProvider;
import android.widget.FrameLayout;
import android.widget.GridLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextClock;
import android.widget.TextView;
import android.widget.Toast;
import java.text.Collator;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** The home screen: a clock, the name of the focused app, and your apps. */
public final class HomeActivity extends Activity {

    /** One app, with its artwork already loaded off the main thread. */
    private static final class App {
        String id;
        String label;
        Drawable art;
        boolean isBanner;
        Intent intent;
        String packageName;
    }

    private final ExecutorService loader = Executors.newSingleThreadExecutor();
    private SharedPreferences prefs;
    private LinearLayout root;
    private TextView title;
    private TextClock clock;
    private GridLayout grid;
    private List<String> shown = new ArrayList<>();
    private Map<String, App> apps = new HashMap<>();
    private String focusedId;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        prefs = getSharedPreferences(Constants.Prefs.FILE, MODE_PRIVATE);
        buildScreen();
    }

    @Override
    protected void onResume() {
        super.onResume();
        loader.execute(() -> {
            Map<String, App> found = new HashMap<>();
            List<String> names = loadApps(found);
            runOnUiThread(() -> {
                if (!isDestroyed()) {
                    apps = found;
                    draw(names);
                }
            });
        });
    }

    @Override
    protected void onDestroy() {
        loader.shutdownNow();
        super.onDestroy();
    }

    /** Back has nowhere to go from a home screen. */
    @Override
    public void onBackPressed() { }

    @Override
    public boolean onKeyUp(int code, KeyEvent event) {
        if (code == KeyEvent.KEYCODE_MENU) {
            showScreenMenu();
            return true;
        }
        return super.onKeyUp(code, event);
    }

    private void buildScreen() {
        int edge = dp(Constants.Layout.EDGE_DP);
        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(edge, edge / 2, edge, 0);
        root.setClipToPadding(false);
        root.setClipChildren(false);

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        title = new TextView(this);
        title.setTextSize(Constants.Layout.TITLE_SP);
        title.setSingleLine(true);
        top.addView(title, new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
        clock = new TextClock(this);
        clock.setTextSize(Constants.Layout.CLOCK_SP);
        top.addView(clock);
        root.addView(top);

        ScrollView scroll = new ScrollView(this);
        scroll.setVerticalScrollBarEnabled(false);
        scroll.setClipToPadding(false);
        scroll.setPadding(0, edge / 2, 0, edge);
        grid = new GridLayout(this);
        grid.setColumnCount(Constants.Layout.COLUMNS);
        grid.setClipChildren(false);
        scroll.addView(grid);
        root.addView(scroll, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));
        setContentView(root);
        paint();
    }

    /** O(n log n) for n apps, from sorting by name. Loads one image per app. */
    private List<String> loadApps(Map<String, App> found) {
        addApps(found, Intent.CATEGORY_LEANBACK_LAUNCHER);
        addApps(found, Intent.CATEGORY_LAUNCHER);
        List<App> sorted = new ArrayList<>(found.values());
        Collator collator = Collator.getInstance();
        sorted.sort((a, b) -> collator.compare(a.label, b.label));
        List<String> names = new ArrayList<>();
        for (App app : sorted) {
            names.add(app.id);
        }
        return names;
    }

    private void addApps(Map<String, App> found, String category) {
        PackageManager pm = getPackageManager();
        Set<String> packages = new HashSet<>();
        for (App app : found.values()) {
            packages.add(app.packageName);
        }
        Intent query = new Intent(Intent.ACTION_MAIN).addCategory(category);
        for (ResolveInfo info : pm.queryIntentActivities(query, 0)) {
            String name = info.activityInfo.packageName;
            // The TV entry of an app wins over its phone entry.
            if (name.equals(getPackageName()) || packages.contains(name)) {
                continue;
            }
            App app = new App();
            ComponentName component = new ComponentName(name, info.activityInfo.name);
            app.id = component.flattenToShortString();
            app.packageName = name;
            app.label = info.loadLabel(pm).toString();
            app.art = info.activityInfo.loadBanner(pm);
            app.isBanner = app.art != null;
            if (!app.isBanner) {
                app.art = info.loadIcon(pm);
            }
            app.intent = new Intent(Intent.ACTION_MAIN).addCategory(category)
                    .setComponent(component)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK
                            | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED);
            found.put(app.id, app);
        }
    }

    private void draw(List<String> available) {
        shown = TileOrder.arrange(
                TileOrder.decode(prefs.getString(Constants.Prefs.ORDER, "")),
                available, hidden());
        redraw();
    }

    /** O(n) views for n shown apps. */
    private void redraw() {
        String wanted = focusedId;
        grid.removeAllViews();
        View focus = null;
        for (String id : shown) {
            App app = apps.get(id);
            View tile = tile(app.label, app.art, app.isBanner);
            tile.setOnClickListener(view -> open(app.intent));
            tile.setOnLongClickListener(view -> {
                showAppMenu(app);
                return true;
            });
            watchFocus(tile, id, app.label);
            grid.addView(tile);
            if (focus == null || id.equals(wanted)) {
                focus = tile;
            }
        }
        // Always present, so the TV can be managed even with every app hidden.
        String label = getString(R.string.settings);
        View settings = tile(label, null, false);
        settings.setOnClickListener(view -> open(new Intent(Settings.ACTION_SETTINGS)));
        settings.setOnLongClickListener(view -> {
            showScreenMenu();
            return true;
        });
        watchFocus(settings, "", label);
        grid.addView(settings);
        if (focus == null || "".equals(wanted)) {
            focus = settings;
        }
        focus.requestFocus();
    }

    private View tile(String label, Drawable art, boolean isBanner) {
        int gap = dp(Constants.Layout.GAP_DP);
        int edges = 2 * dp(Constants.Layout.EDGE_DP);
        int screen = getResources().getDisplayMetrics().widthPixels;
        FrameLayout tile = new FrameLayout(this);
        GridLayout.LayoutParams size = new GridLayout.LayoutParams();
        size.width = (screen - edges) / Constants.Layout.COLUMNS - gap;
        size.height = dp(Constants.Layout.TILE_HEIGHT_DP);
        size.setMargins(gap / 2, gap / 2, gap / 2, gap / 2);
        tile.setLayoutParams(size);
        tile.setFocusable(true);
        tile.setClickable(true);
        tile.setContentDescription(label);
        tile.setBackgroundColor(palette()[2]);
        tile.setClipToOutline(true);
        tile.setOutlineProvider(new ViewOutlineProvider() {
            @Override
            public void getOutline(View view, Outline outline) {
                outline.setRoundRect(0, 0, view.getWidth(), view.getHeight(),
                        dp(Constants.Layout.CORNER_DP));
            }
        });
        if (art == null) {
            TextView text = new TextView(this);
            text.setText(label);
            text.setTextColor(palette()[3]);
            text.setGravity(Gravity.CENTER);
            tile.addView(text);
        } else {
            ImageView image = new ImageView(this);
            image.setImageDrawable(art);
            image.setScaleType(isBanner ? ImageView.ScaleType.CENTER_CROP
                    : ImageView.ScaleType.FIT_CENTER);
            int inset = isBanner ? 0 : gap;
            image.setPadding(inset, inset, inset, inset);
            tile.addView(image);
        }
        return tile;
    }

    private void watchFocus(View tile, String id, String label) {
        tile.setOnFocusChangeListener((view, focused) -> {
            float scale = focused ? Constants.Layout.FOCUS_SCALE : 1f;
            view.animate().scaleX(scale).scaleY(scale)
                    .setDuration(Constants.Layout.FOCUS_MS).start();
            view.setElevation(focused ? dp(Constants.Layout.GAP_DP) : 0);
            GradientDrawable ring = null;
            if (focused) {
                focusedId = id;
                title.setText(label);
                ring = new GradientDrawable();
                ring.setCornerRadius(dp(Constants.Layout.CORNER_DP));
                ring.setStroke(dp(3), palette()[3]);
            }
            view.setForeground(ring);
        });
    }

    private void showAppMenu(App app) {
        String[] items = {getString(R.string.move_earlier), getString(R.string.move_later),
            getString(R.string.hide), getString(R.string.app_info)};
        new AlertDialog.Builder(this).setTitle(app.label).setItems(items, (dialog, which) -> {
            if (which == 0 || which == 1) {
                shown = TileOrder.move(shown, app.id, which == 0 ? -1 : 1);
                prefs.edit().putString(Constants.Prefs.ORDER, TileOrder.encode(shown)).apply();
                redraw();
            } else if (which == 2) {
                Set<String> hidden = hidden();
                hidden.add(app.id);
                prefs.edit().putStringSet(Constants.Prefs.HIDDEN, hidden).apply();
                shown.remove(app.id);
                redraw();
            } else {
                open(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        Uri.fromParts("package", app.packageName, null)));
            }
        }).show();
    }

    private void showScreenMenu() {
        String[] items = {getString(R.string.colours), getString(R.string.show_hidden)};
        new AlertDialog.Builder(this).setItems(items, (dialog, which) -> {
            if (which == 0) {
                int next = (paletteIndex() + 1) % Constants.PALETTES.length;
                prefs.edit().putInt(Constants.Prefs.PALETTE, next).apply();
                paint();
                redraw();
            } else {
                prefs.edit().remove(Constants.Prefs.HIDDEN).apply();
                for (String id : apps.keySet()) {
                    if (!shown.contains(id)) {
                        shown.add(id);
                    }
                }
                redraw();
            }
        }).show();
    }

    private void open(Intent intent) {
        try {
            startActivity(intent);
        } catch (ActivityNotFoundException | SecurityException error) {
            Toast.makeText(this, R.string.cannot_open, Toast.LENGTH_SHORT).show();
        }
    }

    private void paint() {
        int[] colours = palette();
        root.setBackground(new GradientDrawable(
                GradientDrawable.Orientation.TOP_BOTTOM, new int[] {colours[0], colours[1]}));
        title.setTextColor(colours[3]);
        clock.setTextColor(colours[3]);
    }

    /** A copy, because Android forbids changing the set it returns. */
    private Set<String> hidden() {
        return new HashSet<>(prefs.getStringSet(Constants.Prefs.HIDDEN, new HashSet<>()));
    }

    private int paletteIndex() {
        return Math.floorMod(prefs.getInt(Constants.Prefs.PALETTE, 0),
                Constants.PALETTES.length);
    }

    private int[] palette() {
        return Constants.PALETTES[paletteIndex()];
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
