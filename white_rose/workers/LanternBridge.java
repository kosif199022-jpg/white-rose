import java.util.Locale;
import java.util.Random;

class LanternBridge {
    public static void main(String[] args) {
        Random rng = new Random(Long.parseLong(args[0]));
        for (int i = 0; i < 17; i++) {
            double y = 110 + i * 3.25 + rng.nextDouble();
            double span = 72 + i * .42;
            String color = i < 4 ? "#684166" : i < 11 ? "#bc6e53" : "#f6ae62";
            System.out.printf(Locale.ROOT, "%s %.2f %.4f %.4f", color, i % 3 == 0 ? 1.55 : .85,
                              .09 + i*.02, .28 + i*.020);
            for (int j = 0; j <= 24; j++) {
                double a = Math.PI * j / 24.0;
                System.out.printf(Locale.ROOT, " %.3f %.3f", 90 + span*Math.cos(a), y-42*Math.sin(a));
            }
            System.out.println();
        }
    }
}
