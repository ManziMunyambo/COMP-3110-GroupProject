import java.util.ArrayList;
import java.util.Collections;

public final class Median {
    private Median() {
    }

    public static double median(ArrayList<Integer> values) {
        if (values == null || values.isEmpty()) {
            throw new IllegalArgumentException("Values array cannot be empty or null");
        }

        Collections.sort(values);
        int length = values.size();
        int middle = length / 2;
        if (length % 2 == 0) {
            return ((long) values.get(middle) + values.get(middle - 1)) / 2.0;
        }
        return values.get(middle);
    }
}