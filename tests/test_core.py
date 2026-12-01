from dataclasses import dataclass
import pytest
from typing import Optional, Set, List, Union

from dataclasses_json import dataclass_json
import sys


# This test exists *only* to demonstrate a bug on Python 3.9+
# It uses syntax that is not valid on earlier versions of Python!
if sys.version_info >= (3, 9):
    @dataclass_json
    @dataclass
    class Config:
        options: list["Option"]

    @dataclass_json
    @dataclass
    class Option:
        label: str

    @dataclass_json
    @dataclass
    class ConfigWithoutStringOptions:
        options: list[Option]




@pytest.mark.skipif(
    not ((3, 9) < sys.version_info < (3, 11)),
    reason="syntax only valid on Py3.9, but bug disappears after Python 3.11",
)
class TestWarning:
    def test_warns_about_nondeterministic_resolution(self):
        with pytest.warns(UserWarning, match="Assuming hint Option resolves to .*"):
            config = Config.from_dict({"options": [{"label": "scope"}]})
        assert config.to_json() == '{"options": [{"label": "scope"}]}'


    @pytest.mark.filterwarnings("error")
    def test_plain_type_hints_resolve_correctly(self):
        ConfigWithoutStringOptions.from_dict({"options": [{"label": "scope"}]})


@dataclass_json
@dataclass
class UnionItem:
    item_id: int


@dataclass_json
@dataclass
class UnionWrapper:
    payload: Union[UnionItem, str]


def test_union_decode_warning_does_not_include_value():
    with pytest.warns(UserWarning) as record:
        decoded = UnionWrapper.from_dict({"payload": {"secret_key": "sensitive_pii_value"}})
    assert decoded.payload == {"secret_key": "sensitive_pii_value"}
    assert len(record) == 1
    msg = str(record[0].message)
    assert "Failed to decode Union dataclasses." in msg
    assert "sensitive_pii_value" not in msg
    assert "secret_key" not in msg
