public class FibSolver {
    public static int getFibNum(int num) {
        if (num <= 0) return 0;
        if (num == 1) return 1;
        
        int x = 0;
        int y = 1;
        int counter = 2;
        while (counter <= num) {
            int z = x + y;
            x = y;
            y = z;
            counter++;
        }
        return y;
    }
}
