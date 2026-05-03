def calculate_fibonacci(n):
    # This function calculates the nth Fibonacci number
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    
    a = 0
    b = 1
    for i in range(2, n + 1):
        temp = a + b
        a = b
        b = temp
        
    return b

if __name__ == "__main__":
    result = calculate_fibonacci(10)
    print(f"The 10th Fibonacci number is {result}")
