from dataclasses import dataclass
from typing import Dict, List, Optional

from dataclasses_json import dataclass_json
from datetime import date
import dataclasses_json
import dataclasses_json.cfg


@dataclass_json
@dataclass
class Person:
    name: str


@dataclass_json
@dataclass
class PersonWithBirthday:
    name: str
    birthday: date


@dataclass_json
@dataclass
class HistoricalEvents:
    dates: List[date]


@dataclass_json
@dataclass
class PackageDelivery:
    date: Optional[date]


@dataclass_json
@dataclass
class InnerItem:
    inner_val: int


@dataclass_json
@dataclass
class OuterContainer:
    inner_list: List[InnerItem]
    inner_dict: Dict[str, InnerItem]
    inner_instance: InnerItem


class TestGlobalConfig:
    def test_encoder_override(self):
        dataclasses_json.cfg.global_config.encoders[str] = lambda s: s[::-1]
        assert Person("Kobe Bryant").to_json() == '{"name": "tnayrB eboK"}'
        dataclasses_json.cfg.global_config.encoders = {}

    def test_encoder_extension(self):
        dataclasses_json.cfg.global_config.encoders[date] = date.isoformat
        assert PersonWithBirthday("Kobe Bryant", date(1978, 8, 23)).to_json() \
               == '{"name": "Kobe Bryant", "birthday": "1978-08-23"}'
        dataclasses_json.cfg.global_config.encoders = {}

    def test_encoder_and_decoder_extension_in_collections(self):
        dataclasses_json.cfg.global_config.encoders[date] = date.isoformat
        dataclasses_json.cfg.global_config.decoders[date] = date.fromisoformat
        historical_events = HistoricalEvents([date(1918, 11, 11), date(1945, 5, 8)])
        expected_json = '{"dates": ["1918-11-11", "1945-05-08"]}'
        assert historical_events.to_json() == expected_json
        assert HistoricalEvents.from_json(expected_json) == historical_events
        dataclasses_json.cfg.global_config.encoders = {}
        dataclasses_json.cfg.global_config.decoders = {}

    def test_encoder_and_decoder_extension_in_union(self):
        dataclasses_json.cfg.global_config.encoders[date] = date.isoformat
        dataclasses_json.cfg.global_config.decoders[date] = date.fromisoformat
        package_delivery = PackageDelivery(date(2023, 1, 1))
        expected_json = '{"date": "2023-01-01"}'
        assert package_delivery.to_json() == expected_json
        assert PackageDelivery.from_json(expected_json) == package_delivery
        dataclasses_json.cfg.global_config.encoders = {}
        dataclasses_json.cfg.global_config.decoders = {}

    def test_encoder_and_decoder_dataclass_in_containers(self):
        call_count = 0

        def encode_inner(inner: InnerItem) -> int:
            nonlocal call_count
            call_count += 1
            return inner.inner_val

        def decode_inner(val: int) -> InnerItem:
            return InnerItem(inner_val=val)

        dataclasses_json.cfg.global_config.encoders[InnerItem] = encode_inner
        dataclasses_json.cfg.global_config.decoders[InnerItem] = decode_inner
        try:
            outer = OuterContainer(
                inner_list=[InnerItem(1), InnerItem(2)],
                inner_dict={"k": InnerItem(3)},
                inner_instance=InnerItem(4),
            )
            expected_json = '{"inner_list": [1, 2], "inner_dict": {"k": 3}, "inner_instance": 4}'
            assert outer.to_json() == expected_json
            assert call_count == 4
            assert OuterContainer.from_json(expected_json) == outer
        finally:
            dataclasses_json.cfg.global_config.encoders = {}
            dataclasses_json.cfg.global_config.decoders = {}

    def test_encoder_delegating_to_to_dict_in_containers(self):
        def encode_inner(inner: InnerItem) -> Dict[str, int]:
            data = inner.to_dict()
            data["scaled"] = inner.inner_val * 10
            return data

        dataclasses_json.cfg.global_config.encoders[InnerItem] = encode_inner
        try:
            outer = OuterContainer(
                inner_list=[InnerItem(2)],
                inner_dict={"k": InnerItem(3)},
                inner_instance=InnerItem(4),
            )
            assert outer.to_dict() == {
                "inner_list": [{"inner_val": 2, "scaled": 20}],
                "inner_dict": {"k": {"inner_val": 3, "scaled": 30}},
                "inner_instance": {"inner_val": 4, "scaled": 40},
            }
        finally:
            dataclasses_json.cfg.global_config.encoders = {}
