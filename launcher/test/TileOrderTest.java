// Authored by: Shubham Tapadiya
// Created: 2026-12-28
// Updated: 2026-12-28
package tv.unload.home;

import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Set;

/** Runs with plain Java: no Android SDK and no test library needed. */
public final class TileOrderTest {
    private static void same(Object expected, Object actual) {
        if (!expected.equals(actual)) {
            throw new AssertionError("expected " + expected + " but got " + actual);
        }
    }

    public static void main(String[] args) {
        List<String> available = Arrays.asList("a", "b", "c");
        Set<String> none = Collections.emptySet();
        same(Arrays.asList("c", "a", "b"),
                TileOrder.arrange(Arrays.asList("c", "gone"), available, none));
        same(Arrays.asList("a", "c"),
                TileOrder.arrange(Collections.emptyList(), available, Set.of("b")));
        same(Arrays.asList("b", "a", "c"), TileOrder.move(available, "b", -1));
        same(available, TileOrder.move(available, "a", -1));
        same(available, TileOrder.move(available, "c", 1));
        same(available, TileOrder.move(available, "missing", 1));
        same(available, TileOrder.decode(TileOrder.encode(available)));
        same(Collections.emptyList(), TileOrder.decode(""));
        System.out.println("TileOrder: all checks passed");
    }
}
