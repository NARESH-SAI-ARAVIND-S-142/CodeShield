def get_fib_num(num):
    if num <= 0: return 0
    if num == 1: return 1
    
    x = 0
    y = 1
    counter = 2
    while counter <= num:
        z = x + y
        x = y
        y = z
        counter += 1
        
    return y

if __name__ == '__main__':
    # Print the result out
    r = get_fib_num(10)
    print("The 10th Fibonacci number is " + str(r))
