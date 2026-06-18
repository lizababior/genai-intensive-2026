def login():
    pass

def login_with_google(auth_code):
    """
    Authenticates the user using Google OAuth2 auth code.
    Returns user information if successful, or raises an error.
    """
    if not auth_code:
        raise ValueError("Authorization code is required")
        
    print(f"Exchanging authorization code '{auth_code}' for credentials...")
    # Mocking successful token exchange and validation
    user_info = {
        "id": "1234567890",
        "email": "user@gmail.com",
        "verified_email": True,
        "name": "Google User"
    }
    return user_info
