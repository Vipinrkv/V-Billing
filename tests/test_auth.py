# tests/test_auth.py
import pytest
from utils.auth import hash_password, validate_email

def test_hash_password():
    password = "TestPassword123"
    hashed = hash_password(password)
    
    # Check that hash is a string of 64 hex characters (SHA-256)
    assert isinstance(hashed, str)
    assert len(hashed) == 64
    
    # Consistent hashing
    assert hash_password(password) == hashed
    
    # Different passwords yield different hashes
    assert hash_password("other_pass") != hashed

def test_validate_email_valid():
    valid_emails = [
        "test@example.com",
        "user.name@domain.co",
        "user+tag@gmail.com",
        "123@abc.xyz",
        "first.last@sub.domain.org"
    ]
    for email in valid_emails:
        assert validate_email(email) is True

def test_validate_email_invalid():
    invalid_emails = [
        "plainaddress",
        "#@%^%#$@#$@#.com",
        "@domain.com",
        "Joe Smith <joe@smith.com>",
        "email.domain.com",
        "email@domain@domain.com",
        ".email@domain.com",
        "email.@domain.com",
        "email..name@domain.com",
        "email@domain.com (Joe Smith)",
        "email@domain",
        "email@111.222.333.44444"
    ]
    for email in invalid_emails:
        assert validate_email(email) is False
