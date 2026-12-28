// Authored by: Shubham Tapadiya
// Created: 2026-12-28
// Updated: 2026-12-28
package tv.unload.home;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** Remembers the order of tiles. Plain Java, so it is testable without a TV. */
final class TileOrder {
    private static final String SEPARATOR = "\n";

    private TileOrder() { }

    /**
     * Saved apps first, in saved order; new apps after them, in the given order.
     * Time and space: O(s + a) for s saved names and a available names.
     */
    static List<String> arrange(List<String> saved, List<String> available, Set<String> hidden) {
        Set<String> present = new LinkedHashSet<>(available);
        Set<String> result = new LinkedHashSet<>();
        for (String name : saved) {
            if (present.contains(name)) {
                result.add(name);
            }
        }
        result.addAll(present);
        result.removeAll(hidden);
        return new ArrayList<>(result);
    }

    /** Swap a tile with its neighbour. O(n) for n tiles. Edges do nothing. */
    static List<String> move(List<String> order, String name, int step) {
        List<String> result = new ArrayList<>(order);
        int from = result.indexOf(name);
        int to = from + step;
        if (from >= 0 && to >= 0 && to < result.size()) {
            result.set(from, result.get(to));
            result.set(to, name);
        }
        return result;
    }

    static String encode(List<String> names) {
        return String.join(SEPARATOR, names);
    }

    static List<String> decode(String text) {
        List<String> names = new ArrayList<>();
        for (String name : text.split(SEPARATOR)) {
            if (!name.isEmpty()) {
                names.add(name);
            }
        }
        return names;
    }
}
