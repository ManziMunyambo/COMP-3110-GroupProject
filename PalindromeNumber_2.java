public final class PalindromeNumber {

    public static boolean isPalindrome(int number) {
        if (number < 0) {
            throw new IllegalArgumentException("Number cannot be negative");
        }
        int reverseNumber = 0;
        int numberCopy = number;
        //reverse the digits
        while (numberCopy != 0) {
            int remainder = numberCopy % 10;
            reverseNumber = reverseNumber * 10 + remainder;
            numberCopy = numberCopy / 10;
        }
        return number == reverseNumber;
    }
}