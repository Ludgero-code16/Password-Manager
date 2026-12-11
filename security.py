
# Import operating system functions for random salt generation.
import os

# Import hashlib for secure password hashing.
import hashlib

# Import hmac for secure hash comparison.
import hmac

# Import base64 to format encryption keys.
import base64

# Import Fernet for authenticated encryption and decryption.
from cryptography.fernet import Fernet


# Number of iterations used by PBKDF2.
# This increases the computational cost of password guessing.
ITERATIONS = 600_000


# Generate a random 32-byte salt.
def generate_salt():

    return os.urandom(32)


# Convert a master password into a secure password hash.
def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )


# Verify whether the entered master password is correct.
def verify_password(password, salt, stored_hash):

    # Calculate the hash of the entered password.
    calculated_hash = hash_password(password, salt)

    # Compare the calculated hash with the stored hash.
    return hmac.compare_digest(
        calculated_hash,
        stored_hash
    )


# Derive an encryption key from the master password.
def generate_encryption_key(password, salt):

    # Generate a 32-byte key using PBKDF2.
    key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS,
        dklen=32
    )

    # Convert the key into the format required by Fernet.
    return base64.urlsafe_b64encode(key)


# Encrypt information before storing it in the database.
def encrypt_data(data, key):

    cipher = Fernet(key)

    return cipher.encrypt(data.encode("utf-8"))


# Decrypt information for the authenticated user.
def decrypt_data(encrypted_data, key):

    cipher = Fernet(key)

    return cipher.decrypt(encrypted_data).decode("utf-8")


# Independent security tests using dummy credentials.
if __name__ == "__main__":

    master_password = "TestPassword123!"

    # Generate separate salts for authentication and encryption.
    auth_salt = generate_salt()
    encryption_salt = generate_salt()

    # Test password hashing.
    password_hash = hash_password(
        master_password,
        auth_salt
    )

    print("Password hashing successful.")

    # Test correct password verification.
    verified = verify_password(
        master_password,
        auth_salt,
        password_hash
    )

    print("Password verification:", verified)

    # Test incorrect password rejection.
    incorrect = verify_password(
        "WrongPassword",
        auth_salt,
        password_hash
    )

    print("Incorrect password accepted:", incorrect)

    # Generate the encryption key.
    key = generate_encryption_key(
        master_password,
        encryption_salt
    )

    # Test encryption and decryption.
    original = "ExamplePassword123!"

    encrypted = encrypt_data(original, key)
    decrypted = decrypt_data(encrypted, key)

    print("Encryption successful.")
    print("Decryption successful:", decrypted == original)
