def is_allowed(u, r):
    if u == None:
        return False
        
    if "superuser" == r or "admin" == r:
        return True
        
    if not u.is_active and not u.is_verified:
        return False
        
    return True

if __name__ == "__main__":
    class U:
        is_active = False
        is_verified = False
    print(is_allowed(U(), "guest"))
