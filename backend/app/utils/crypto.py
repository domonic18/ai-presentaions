from cryptography.fernet import Fernet


def get_fernet(b64_key: str) -> Fernet:
    """使用已生成的 urlsafe_b64 编码密钥构建 Fernet 实例"""
    return Fernet(b64_key.encode("utf-8"))


def encrypt_string(plain_text: str, b64_key: str) -> str:
    f = get_fernet(b64_key)
    token = f.encrypt(plain_text.encode("utf-8"))
    return token.decode("utf-8")


def decrypt_string(token: str, b64_key: str) -> str:
    f = get_fernet(b64_key)
    plain = f.decrypt(token.encode("utf-8"))
    return plain.decode("utf-8")


