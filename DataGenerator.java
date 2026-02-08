import java.time.LocalDateTime;
import java.time.Duration;
import java.util.Random;

public class DataGenerator {
    public static void main(String[] args) {
        Random random = new Random();
        LocalDateTime startDateTime = LocalDateTime.of(2023, 10, 10, 16, 30, 0);
        LocalDateTime endDateTime = LocalDateTime.of(2023, 10, 10, 18, 0, 0);
        Duration maxDuration = Duration.ofMinutes(10);
        for (int i = 0; i < 35; i++) {
            LocalDateTime startTime = startDateTime.plusSeconds(random.nextInt((int) Duration.between(startDateTime, endDateTime).getSeconds()));
            LocalDateTime endTime = startTime.plusSeconds(random.nextInt((int) maxDuration.getSeconds()));
            Duration duration = Duration.between(startTime, endTime);
            System.out.printf("Data %d: Start Time: %s, End Time: %s, Duration: %d minutes %d seconds\n", i+1, startTime, endTime, duration.toMinutes(), duration.getSeconds() % 60);
        }
    }
}