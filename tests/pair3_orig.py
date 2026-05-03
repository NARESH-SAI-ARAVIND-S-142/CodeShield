def check_access(user, role):
    if user is None:
        return False
    if role == "admin" or role == "superuser":
        return True
    if not (user.is_active or user.is_verified):
        return False
    return True

if __name__ == "__main__":
    class User:
        is_active = False
        is_verified = False
    print(check_access(User(), "guest"))
