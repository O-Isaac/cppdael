# cppdael_ng

A fast C++ Rijndael (AES) encryption and decryption library for Python.

`cppdael_ng` is a maintained fork of the original
[cppdael](https://github.com/tsunyoku/cppdael) project. It provides a native
CPython extension with both encryption and decryption support, so it can be
used to process data at C++ speed without a Python-only crypto bottleneck.

## Credits

`cppdael_ng` builds on the work of the original `cppdael` authors and
contributors:

- **[tsunyoku](https://github.com/tsunyoku)** — original author of `cppdael`
  and its Rijndael Python bindings.
- **[squaresmile](https://github.com/squaresmile)** — contributions to the
  project, including packaging improvements, cross-platform builds, and type
  stubs.

Thank you to both for making this project possible. `cppdael_ng` is maintained
by [O-Isaac](https://github.com/O-Isaac).

## Features

- Encrypt and decrypt data with Rijndael from Python.
- Supports **ECB**, **CBC**, and **CFB** modes.
- Supports 16, 24, and 32-byte block sizes.
- Supports 128, 192, and 256-bit keys.
- High-level string helpers (`encrypt_string` / `decrypt_string`) and a
  lower-level `Rijndael` API.
- PKCS#7 padding helpers (`pad` / `unpad`).
- Native C++ implementation for low overhead and high throughput.
- Type hints included via `py.typed`.

## Installation

### From source

Building requires a C++ compiler and Python 3.6 or newer.

```bash
git clone https://github.com/O-Isaac/cppdael.git
cd cppdael
python -m pip install .
```

The package distribution is named `cppdael_ng`, while the Python module keeps
the import name `cppdael` for compatibility:

```python
import cppdael
```

### Building with CMake

The repository also includes a CMake build using pybind11:

```bash
git submodule update --init
cmake -S . -B build
cmake --build build
```

## Usage

### High-level string helpers

`encrypt_string` and `decrypt_string` use 256-bit Rijndael in CBC mode with a
32-byte block size. Input data must be a multiple of 32 bytes.

```python
from cppdael import encrypt_string, decrypt_string

key = "osu!-scoreburgr---------20211103"
iv = b"0123456789abcdef0123456789abcdef"
plain_text = b"0123456789abcdef0123456789abcdef"

cipher_text = encrypt_string(plain_text, key, iv)
recovered = decrypt_string(cipher_text, key, iv)

assert recovered == plain_text
```

Both helpers accept `str` or `bytes` values for the data, key, and IV.

### Low-level API

Use `encrypt` and `decrypt` directly when you need control over the mode,
block size, or key size:

```python
from cppdael import MODE_CBC, decrypt, encrypt

key = b"osu!-scoreburgr---------20211103"
iv = b"0123456789abcdef0123456789abcdef"
plain_text = b"0123456789abcdef0123456789abcdef"

cipher_text = encrypt(MODE_CBC, 32, key, iv, plain_text, 32)
recovered = decrypt(MODE_CBC, 32, key, iv, cipher_text, 32)

assert recovered == plain_text
```

Modes are exposed as constants:

| Constant    | Value | Mode |
| ----------- | ----- | ---- |
| `MODE_ECB`  | `0`   | ECB  |
| `MODE_CBC`  | `1`   | CBC  |
| `MODE_CFB`  | `2`   | CFB  |

The `Rijndael` class is also available for repeated operations:

```python
from cppdael import MODE_CBC, Rijndael

key = b"osu!-scoreburgr---------20211103"
iv = b"0123456789abcdef0123456789abcdef"
plain_text = b"0123456789abcdef0123456789abcdef"

cipher_text = Rijndael(MODE_CBC, 32, key, iv).encrypt(plain_text)
recovered = Rijndael(MODE_CBC, 32, key, iv).decrypt(cipher_text)

assert recovered == plain_text
```

### PKCS#7 padding

Use `pad` and `unpad` to prepare block-aligned data or remove PKCS#7 padding
after decryption:

```python
from cppdael import pad, unpad

padded = pad(b"hello")          # 16 bytes by default
assert unpad(padded) == b"hello"

padded = pad(b"hello", 32)      # custom block size
assert unpad(padded, 32) == b"hello"
```

`pad` always adds between 1 and `block_size` padding bytes, including a full
block when the input is already aligned. `unpad` raises `ValueError` when the
data is not block-aligned or the padding is invalid.

## Testing

Install the test dependencies and run pytest:

```bash
python -m pip install pytest pycryptodome py3rijndael
pytest ./tests/example.py
```

The tests verify encryption and decryption against `py3rijndael` and also
include timing comparisons between the C++ bindings and the pure-Python
implementation.

## Troubleshooting

The native bindings raise descriptive `ValueError` messages instead of hiding
the underlying failure:

- `decrypt input length must be a non-zero multiple of block size N` — the
  ciphertext length does not match the block size passed to `decrypt` or
  `Rijndael`. For osu! score data, use a 32-byte block size.
- `invalid key size` — the key could not be normalized to 16, 24, or 32 bytes.
- `Rijndael instance is not initialized` — the object was created without a
  successful `__init__` call.

## License

Licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).
