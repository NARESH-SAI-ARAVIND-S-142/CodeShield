def bs(a, t):
    l = 0
    h = len(a) - 1
    while l <= h:
        m = l + (h - l) // 2
        
        if a[m] < t: l = m + 1
        elif a[m] > t: h = m - 1
        else: return m
        
    return -1

if __name__ == "__main__":
    print(bs([1, 3, 5, 7, 9], 5))
