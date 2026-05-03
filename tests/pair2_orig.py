def calculate_stats(numbers):
    total = sum(numbers)
    count = len(numbers)
    avg = total / count if count > 0 else 0
    maximum = max(numbers) if count > 0 else None
    minimum = min(numbers) if count > 0 else None
    return {"avg": avg, "max": maximum, "min": minimum}

if __name__ == "__main__":
    nums = [1, 2, 3, 4, 5]
    print(calculate_stats(nums))
