import string
import random

BASE62_ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase

def encode_base62(num: int) -> str:
    """
    Convert number to base62 string
    
    Example:
      12345 → dnh
    """
    if num == 0:
        return BASE62_ALPHABET[0]
    
    result = []
    while num:
        num, remainder = divmod(num, 62)
        result.append(BASE62_ALPHABET[remainder])
    
    return ''.join(reversed(result))

def decode_base62(code: str) -> int:
    """
    Convert base62 string to number
    
    Example:
      dnh → 12345
    """
    num = 0
    for char in code:
        num = num * 62 + BASE62_ALPHABET.index(char)
    return num

def generate_short_code(length: int = 6) -> str:
    """
    Generate random short code
    
    Used as fallback if base62 fails
    """
    return ''.join(random.choices(BASE62_ALPHABET, k=length))