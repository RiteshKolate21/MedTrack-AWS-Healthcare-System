import re

def validate_email(email):
    """
    Validates email format using regex.
    """
    if not email:
        return False
    email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(email_regex, email.strip()))

def validate_password(password):
    """
    Validates password strength:
    - Minimum 8 characters.
    - At least one uppercase letter.
    - At least one lowercase letter.
    - At least one digit.
    - At least one special character.
    """
    if not password:
        return False, "Password is required."
        
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
        
    if not any(char.isupper() for char in password):
        return False, "Password must contain at least one uppercase letter."
        
    if not any(char.islower() for char in password):
        return False, "Password must contain at least one lowercase letter."
        
    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one digit."
        
    special_characters = re.compile(r'[@_!#$%^&*()<>?/\|}{~:]')
    if not special_characters.search(password):
        return False, "Password must contain at least one special character (e.g. @, !, #, $, etc.)."
        
    return True, ""

def validate_required_fields(data_dict, required_list):
    """
    Checks if all required keys exist and are non-empty in data_dict.
    Returns a list of missing field display names.
    """
    missing = []
    for field in required_list:
        val = data_dict.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
    return missing
