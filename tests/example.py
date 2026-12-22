from base64 import b64decode
from py3rijndael import RijndaelCbc, ZeroPadding
import pytest

from cppdael import (
    encrypt,
    decrypt,
    encrypt_string,
    decrypt_string,
    pad,
    unpad,
    Rijndael,
    MODE_CBC,
)
import timeit

RUN_COUNT = 1000  # how many times it should run the func to get an accurate average

key = "osu!-scoreburgr---------20211103"
iv = b64decode("8cpBI5PTxOlfDqXN9dE2OBothneHAmQZlN99K6zEkxI=")
cipher = b64decode(
    "2rQUjbqnBfb5CdnfcdACG+IjeYlTkE9cHxD3y1aPxkHQVSa5ZCHb/gS2lV95U5C6K5zcMwZVc/q1OpPR5A4i7+s3NTR2jIzuh7dfLT260+HhHh/nlDENYDvVML3PHBxTzmjKgaN66XfZ/RrGRre3TwqvwEnMc6rrga97MZBAG8UdZmbMOwEeDhKhva6x9tagmorT8BqzNpD3w+L4+wKGXg=="
)
decrypted_value = b"62ec0dcd994ccd1b385f90c0a8b3c4d3:tsunyoku :1cb0428f1646ac39168121b322872824:57:2:0:14:2:1:17810:62:False:F:144:False:0:211127230146:20211103\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14\x14"


def decrypt_cpp_string():
    return decrypt_string(cipher, key, iv)


def decrypt_cpp_bytes():
    return decrypt(MODE_CBC, 32, key.encode(), iv, cipher, 32)


def decrypt_cpp_cls():
    return Rijndael(MODE_CBC, 32, key.encode(), iv).decrypt(cipher)


def decrypt_py():
    aes = RijndaelCbc(key=key, iv=iv, padding=ZeroPadding(32), block_size=32)
    return aes.decrypt(cipher)


def encrypt_cpp_string():
    return encrypt_string(decrypted_value, key, iv)


def encrypt_cpp_bytes():
    return encrypt(MODE_CBC, 32, key.encode(), iv, decrypted_value, 32)


def encrypt_cpp_cls():
    return Rijndael(MODE_CBC, 32, key.encode(), iv).encrypt(decrypted_value)


# generate tests for pytest
def _make_test(func, expected):
    def test():
        assert func() == expected

    test.__name__ = f"test_{func.__name__}"
    return test


for func in [decrypt_cpp_string, decrypt_cpp_bytes, decrypt_cpp_cls, decrypt_py]:
    globals()[f"test_{func.__name__}"] = _make_test(func, decrypted_value)

for func in [encrypt_cpp_string, encrypt_cpp_bytes, encrypt_cpp_cls]:
    globals()[f"test_{func.__name__}"] = _make_test(func, cipher)


def test_pad_default():
    assert pad(b"") == b"\x10" * 16
    assert pad(b"hello") == b"hello" + b"\x0b" * 11
    assert pad(b"0123456789abcdef") == b"0123456789abcdef" + b"\x10" * 16


def test_unpad_default():
    assert unpad(pad(b"")) == b""
    assert unpad(pad(b"hello")) == b"hello"
    assert unpad(pad(b"0123456789abcdef")) == b"0123456789abcdef"


def test_pad_unpad_block_size():
    for block_size in (16, 24, 32):
        for data in (b"", b"a", b"a" * block_size, b"a" * (block_size + 1)):
            padded = pad(data, block_size)
            assert len(padded) % block_size == 0
            assert len(padded) > len(data)
            assert unpad(padded, block_size) == data


def test_pad_unpad_keywords():
    assert pad(b"hello", block_size=8) == b"hello" + b"\x03" * 3
    assert unpad(b"hello" + b"\x03" * 3, block_size=8) == b"hello"


@pytest.mark.parametrize("block_size", [0, 256])
def test_pad_invalid_block_size(block_size):
    with pytest.raises(ValueError):
        pad(b"data", block_size)


@pytest.mark.parametrize("block_size", [0, 256])
def test_unpad_invalid_block_size(block_size):
    with pytest.raises(ValueError):
        unpad(b"data", block_size)


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"short",
        b"0123456789abcde\x02",
        b"0123456789abcde\x11",
    ],
)
def test_unpad_invalid_padding(data):
    with pytest.raises(ValueError):
        unpad(data)


def test_decrypt_reports_misaligned_input():
    with pytest.raises(ValueError, match="non-zero multiple of block size 32"):
        decrypt(MODE_CBC, 32, key.encode(), iv, cipher[:-1], 32)


def test_rijndael_reports_misaligned_input():
    rj = Rijndael(MODE_CBC, 32, key.encode(), iv)
    with pytest.raises(ValueError, match="non-zero multiple of block size 32"):
        rj.decrypt(cipher[:-1])


def test_rijndael_block_method_reports_wrong_block_size():
    rj = Rijndael(MODE_CBC, 32, key.encode(), iv)
    with pytest.raises(ValueError, match="expects exactly 32 bytes, got 5"):
        rj.decrypt_block(b"short")


def test_invalid_key_size_is_reported():
    with pytest.raises(ValueError, match="invalid key size"):
        Rijndael(MODE_CBC, 32, b"short", iv)
    with pytest.raises(ValueError, match="invalid key size"):
        decrypt(MODE_CBC, 32, b"short", iv, cipher)


if __name__ == "__main__":
    tests = []
    for func in [decrypt_cpp_string, decrypt_cpp_bytes, decrypt_cpp_cls, decrypt_py]:
        # 1. assert correctnes
        fname = func.__name__
        try:
            assert decrypted_value == func()
        except:
            print(f"{fname} failed to produce a correct result")

        total = timeit.timeit(func, number=RUN_COUNT)
        avg = total * 1000 / RUN_COUNT
        print(f"Time taken to run {fname}: {avg:.2f}ms")

    for func in [encrypt_cpp_string, encrypt_cpp_bytes, encrypt_cpp_cls]:
        fname = func.__name__
        try:
            assert cipher == func()
        except:
            print(f"{fname} failed to produce a correct result")

        total = timeit.timeit(func, number=RUN_COUNT)
        avg = total * 1000 / RUN_COUNT
        print(f"Time taken to run {fname}: {avg:.2f}ms")
