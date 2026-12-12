public final class TemperatureConverter {

    private static final double KELVIN_OFFSET = 273.15;

    public static double celsiusToFahrenheit(double celsius) {
        return celsius * 9.0 / 5.0 + 32.0;
    }

    public static double fahrenheitToCelsius(double fahrenheit) {
        return (fahrenheit - 32.0) * 5.0 / 9.0;
    }

    public static double celsiusToKelvin(double celsius) {
        return celsius + KELVIN_OFFSET;
    }

    public static double fahrenheitToKelvin(double fahrenheit) {
        return celsiusToKelvin(fahrenheitToCelsius(fahrenheit));
    }

    public static double kelvinToCelsius(double kelvin) {
        return kelvin - KELVIN_OFFSET;
    }

    public static double kelvinToFahrenheit(double kelvin) {
        return (kelvin - KELVIN_OFFSET) * 9.0 / 5.0 + 32.0;
    }
}