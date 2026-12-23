"""Artefak gaya pytest untuk 488 (dijalankan bila pytest terinstal:
`pytest test_password.py -v`). Di lingkungan ini pytest belum terinstal,
jadi eksekusi nyata dilakukan runner padanan di main.py dengan kasus sama."""
import pytest
from main import validate_password

@pytest.mark.parametrize("pw,expected", [
    ("Abcdefg1", True), ("abcdefg1", False), ("ABCDEFG1", False),
    ("Abcdefgh", False), ("Ab1", False), ("", False),
    ("KataSandi123", True), ("12345678", False),
])
def test_validate_password(pw, expected):
    assert validate_password(pw)[0] is expected

def test_validate_password_raises():
    with pytest.raises(TypeError):
        validate_password(12345678)
