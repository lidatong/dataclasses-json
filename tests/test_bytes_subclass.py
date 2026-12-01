from dataclasses import dataclass
from typing import List, Optional

from dataclasses_json import DataClassJsonMixin


class CustomBytes(bytes):
    """Mimics hexbytes.HexBytes by rejecting list inputs in __new__."""

    def __new__(cls, val):
        if isinstance(val, str):
            val = bytes.fromhex(val[2:] if val.startswith("0x") else val)
        elif not isinstance(val, (bytes, bytearray)):
            raise TypeError(f"Cannot convert {val!r} of type {type(val)} to bytes")
        return super().__new__(cls, val)


@dataclass
class Example(DataClassJsonMixin):
    name: str
    hex_bytes: CustomBytes = CustomBytes("0x0001")
    optional_bytes: Optional[CustomBytes] = None
    bytes_list: Optional[List[CustomBytes]] = None


class TestBytesSubclass:
    def test_default_bytes_subclass_from_dict(self):
        decoded = Example.from_dict({"name": "Example"})
        assert decoded.name == "Example"
        assert isinstance(decoded.hex_bytes, CustomBytes)
        assert decoded.hex_bytes == CustomBytes(b"\x00\x01")

    def test_bytes_subclass_round_trip_json(self):
        original = Example(
            name="Example",
            hex_bytes=CustomBytes(b"\x01\x02"),
            optional_bytes=CustomBytes(b"\x03"),
            bytes_list=[CustomBytes(b"\x04\x05")],
        )
        decoded = Example.from_json(original.to_json())
        assert decoded == original
        assert isinstance(decoded.hex_bytes, CustomBytes)
        assert isinstance(decoded.optional_bytes, CustomBytes)
        assert isinstance(decoded.bytes_list[0], CustomBytes)

    def test_bytes_subclass_from_bytes_and_hex_str(self):
        decoded = Example.from_dict(
            {
                "name": "Example",
                "hex_bytes": b"\x0a\x0b",
                "optional_bytes": "0x0c0d",
            }
        )
        assert decoded.hex_bytes == CustomBytes(b"\x0a\x0b")
        assert isinstance(decoded.hex_bytes, CustomBytes)
        assert decoded.optional_bytes == CustomBytes(b"\x0c\x0d")
        assert isinstance(decoded.optional_bytes, CustomBytes)
