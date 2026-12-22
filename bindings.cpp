#include <pybind11/pybind11.h>
#include <iostream>
#include <stdexcept>
#include "rijndael.h"

namespace py = pybind11;

std::string pad(std::string data, int block_size = 16)
{
    if (block_size < 1 || block_size > 255)
        throw std::invalid_argument("block_size must be between 1 and 255");

    const std::size_t padding = block_size - (data.size() % block_size);
    data.append(padding, static_cast<char>(padding));
    return data;
}

std::string unpad(std::string data, int block_size = 16)
{
    if (block_size < 1 || block_size > 255)
        throw std::invalid_argument("block_size must be between 1 and 255");
    if (data.empty() || data.size() % block_size != 0)
        throw std::invalid_argument("data length must be a non-zero multiple of block_size");

    const unsigned char padding = static_cast<unsigned char>(data.back());
    if (padding < 1 || padding > block_size || padding > data.size())
        throw std::invalid_argument("invalid PKCS#7 padding");
    for (std::size_t i = data.size() - padding; i < data.size(); i++)
    {
        if (static_cast<unsigned char>(data[i]) != padding)
            throw std::invalid_argument("invalid PKCS#7 padding");
    }

    data.resize(data.size() - padding);
    return data;
}

std::string encrypt(std::string buffer, std::string key, std::string iv)
{
    return encrypt_string(buffer, key, iv);
}

std::string decrypt(std::string buffer, std::string key, std::string iv)
{
    return decrypt_string(buffer, key, iv); // this probably doesn't need to be standalone
}

PYBIND11_MODULE(cppdael, handle) {
    handle.doc() = "Python wrapper around a C++ Rijndael implementation.";
    handle.def("pad", &pad, py::arg("data"), py::arg("block_size") = 16);
    handle.def("unpad", &unpad, py::arg("data"), py::arg("block_size") = 16);
    handle.def("encrypt", &encrypt);
    handle.def("decrypt", &decrypt);
}
