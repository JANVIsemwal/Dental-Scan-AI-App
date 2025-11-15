from passlib.context import CryptContext

# --------------------------------------------------------------------
# 🔐 PASSWORD HASHING CONFIGURATION
# --------------------------------------------------------------------
# Using bcrypt — a widely trusted and secure hashing algorithm.
# Passlib handles salt generation automatically for each hash.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --------------------------------------------------------------------
# 🔍 PASSWORD VERIFICATION
# --------------------------------------------------------------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies whether the provided plain-text password matches
    the securely hashed password stored in the database.
    """
    return pwd_context.verify(plain_password, hashed_password)

# --------------------------------------------------------------------
# 🧩 PASSWORD HASH GENERATION
# --------------------------------------------------------------------
def get_password_hash(password: str) -> str:
    """
    Hashes the provided plain-text password using bcrypt and returns
    the secure hashed version (includes salt automatically).
    """
    return pwd_context.hash(password)
