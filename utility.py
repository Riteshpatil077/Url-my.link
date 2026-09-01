
import string
import random
import hashlib
from datetime import datetime

def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choices(characters, k=length))

def generate_short_code_from_url(url, length=6):

    hash_value = hashlib.md5(url.encode()).hexdigest()

    return hash_value[:length]


def validate_url(url):
    if not url.startswith(('http://', 'https://')):
        return False, "Url must start with http:/ or https://"
    
    if len(url) < 10:
        return False, "Url is too short"

    if len(url) >2048:
        return False, "Url is too long (max 2048)"

    try:

        parts = url.split('://')[1]

        domain = parts.split('/')[0]

        if '.' not in domain:
            return False, "Invalid URL: No domain"
        return True,"Valid URL"

    except Exception:
        return False, 'Invalid URL format'


def format_stats(url_record):
    return url_record.to_dict()
