from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from dataclasses_json import DataClassJsonMixin, cfg


class CustomNested:
    def __init__(self, my_str: str, my_int: int = 1) -> None:
        self._my_str = my_str
        self._my_int = my_int

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, CustomNested):
            return False
        return (self._my_str, self._my_int) == (other._my_str, other._my_int)

    def to_dict(self) -> dict[str, str]:
        return {"my_str": self._my_str}

    @classmethod
    def from_dict(cls, asdict: dict[str, str]) -> CustomNested:
        return cls(my_str=asdict["my_str"])


@dataclass
class CustomNestedDataclass(DataClassJsonMixin):
    value: int


@dataclass
class Container(DataClassJsonMixin):
    my_nested_inst: CustomNested
    my_nested_dc: CustomNestedDataclass


class TestGlobalConfigFutureAnnotations:
    def test_global_encoder_and_decoder_with_future_annotations(self):
        cfg.global_config.encoders[CustomNested] = CustomNested.to_dict
        cfg.global_config.decoders[CustomNested] = CustomNested.from_dict
        cfg.global_config.encoders[CustomNestedDataclass] = lambda x: {"custom": x.value}
        cfg.global_config.decoders[CustomNestedDataclass] = lambda d: CustomNestedDataclass(d["custom"])
        try:
            obj = Container(CustomNested("asdf"), CustomNestedDataclass(42))
            serialized = obj.to_json()
            assert serialized == '{"my_nested_inst": {"my_str": "asdf"}, "my_nested_dc": {"custom": 42}}'
            assert Container.from_json(serialized) == obj
        finally:
            cfg.global_config.encoders = {}
            cfg.global_config.decoders = {}
