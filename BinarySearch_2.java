import com.thealgorithms.devutils.searches.SearchAlgorithm;

class BinarySearch implements SearchAlgorithm {
    
    private <T extends Comparable<T>> int search(T[] array, T key, 
                                                int left, int right) {
        if (right < left) {
            return -1; 
        }

        int mid = (left + right) >>> 1; 

        int cmp = key.compareTo(array[mid]);

        if (cmp == 0) {
            return mid;
        }
       
        else if (cmp < 0) {
           
            return search(array, key, left, mid - 1);
        }
       
        else {
            return search(array, key, mid + 1, right);
        }
    }

    @Override
    public <T extends Comparable<T>> int find(T[] array, T key) {
        if (array == null || array.length == 0 || key == null) {
            return -1;
        }

        int lastIndex = array.length - 1; 
        return search(array, key, 0, lastIndex);
    }
}