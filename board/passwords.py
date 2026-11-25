import hashlib
# Password handling. FLAW upcoming

def hash_password(raw_password):
    from django.contrib.auth.hashers import make_password
    hashed_password = make_password(raw_password)

    return hashed_password


def password_ok(raw_password, stored):
    from django.contrib.auth.hashers import check_password
    ok = check_password(raw_password, stored)

    return ok
