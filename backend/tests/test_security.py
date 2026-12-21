from backend.app.core.security import hash_password, verify_password


def test_password_is_hashed():
    password = "NexoraTest@123"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert hashed_password.startswith("$argon2")


def test_correct_password_is_verified():
    password = "NexoraTest@123"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_incorrect_password_is_rejected():
    hashed_password = hash_password("NexoraTest@123")

    assert verify_password("WrongPassword", hashed_password) is False