class BubbleSort implements SortAlgorithm {

    @Override
    public <T extends Comparable<T>> T[] sort(T[] array) {
        if (array == null) {
            return array;
        }
        for (int i = 1, n = array.length; i < n; i++) {
            boolean didSwap = false;
            for (int j = 0; j < n - i; j++) {
                if (SortUtils.greater(array[j], array[j + 1])) {
                    SortUtils.swap(array, j, j + 1);
                    didSwap = true;
                }
            }
            if (!didSwap) break;
        }
        return array;
    }
}