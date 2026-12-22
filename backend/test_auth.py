from auth import hash_password, verify_password

password = "test123"

hashed = hash_password(password)

print("Hashed password:", hashed)
print("Password verification:", verify_password(password, hashed))