def get_even_squares(numbers):
    result = []
    for num in numbers:
        if num % 2 == 0:
            result.append(num * num)
    return result

if __name__ == "__main__":
    print(get_even_squares([1, 2, 3, 4, 5, 6]))
