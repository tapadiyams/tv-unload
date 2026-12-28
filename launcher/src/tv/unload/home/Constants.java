// Authored by: Shubham Tapadiya
// Created: 2026-12-28
// Updated: 2026-12-28
package tv.unload.home;

/** Fixed values for the launcher, grouped by purpose. */
final class Constants {
    private Constants() { }

    static final class Layout {
        static final int COLUMNS = 5;
        static final int EDGE_DP = 48;
        static final int GAP_DP = 20;
        static final int TILE_HEIGHT_DP = 92;
        static final int CORNER_DP = 10;
        static final float FOCUS_SCALE = 1.08f;
        static final int FOCUS_MS = 130;
        static final int TITLE_SP = 30;
        static final int CLOCK_SP = 22;
    }

    static final class Prefs {
        static final String FILE = "home";
        static final String ORDER = "order";
        static final String HIDDEN = "hidden";
        static final String PALETTE = "palette";
    }

    /** Each palette is {top, bottom, tile, text}. */
    static final int[][] PALETTES = {
        {0xFF14323A, 0xFF0A171C, 0xFF24505A, 0xFFE9F1EF},
        {0xFF4A2A1F, 0xFF190D0A, 0xFF6B4030, 0xFFFBEEDF},
        {0xFF26334F, 0xFF0C111D, 0xFF3A4C73, 0xFFEAF0FB},
        {0xFFE8E4D9, 0xFFCBD3C8, 0xFFB3C0B3, 0xFF1D2A24},
        {0xFF000000, 0xFF000000, 0xFF1E1E1E, 0xFFF2F2F2},
    };
}
