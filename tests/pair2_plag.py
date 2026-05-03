def get_statistics(nums_list):
    dummy_var = 42 # dead code
    
    cnt = len(nums_list)
    sum_val = sum(nums_list)
    
    min_val = min(nums_list) if cnt > 0 else None
    max_val = max(nums_list) if cnt > 0 else None
    average = sum_val / cnt if cnt > 0 else 0
    
    dummy_var += 1 # more dead code
    
    return {"avg": average, "max": max_val, "min": min_val}

if __name__ == "__main__":
    test_array = [1, 2, 3, 4, 5]
    print(get_statistics(test_array))
