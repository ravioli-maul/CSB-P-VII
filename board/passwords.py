import hashlib
# Password handling.

def hash_password(raw_password):
    # FLAW 2 (A02 Cryptographic Failures): MD5 with no salt is a really bad cryptograpically.
    # There are many precomputed rainbow tables for MD5, and brute-forcing MD5 is trivial with reasonalbly modern hardware.
    hashed_password = hashlib.md5(raw_password.encode()).hexdigest()
    
    # FIX: Replace above with the commented lines below. Also fix the password_ok function below at the same time. 
    # You will need to re-seed or replace existing passwords in database.
    #from django.contrib.auth.hashers import make_password
    #hashed_password = make_password(raw_password)

    return hashed_password


def password_ok(raw_password, stored):
    # FLAW 2, same change as hash_password. Fix both at same time.
    ok = hashlib.md5(raw_password.encode()).hexdigest() == stored

    # FIX: Comment above line, uncomment below.
    # Updated 20261211 to accept both versions of hashes.
    #from django.contrib.auth.hashers import check_password
    #if '$' in stored:
    #    ok = check_password(raw_password, stored)
    #else:
    #    ok = hashlib.md5(raw_password.encode()).hexdigest() == stored
    

    return ok
