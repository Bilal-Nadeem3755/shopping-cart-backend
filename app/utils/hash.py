from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def hash_password(password: str) -> str:
    """
    bcrypt max 72 bytes ka issue fix
    """
    password_bytes = password.encode("utf-8")[:72]
    safe_password = password_bytes.decode("utf-8", errors="ignore")
    return pwd_context.hash(safe_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Login ke time password verify
    """
    plain_bytes = plain_password.encode("utf-8")[:72]
    safe_plain = plain_bytes.decode("utf-8", errors="ignore")
    return pwd_context.verify(safe_plain, hashed_password)
