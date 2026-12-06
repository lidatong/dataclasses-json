import asyncio
import json
from dataclasses import dataclass, field

from dataclasses_json import DataClassJsonMixin, config


def test_to_json_excludes_asyncio_task():
    @dataclass
    class Job(DataClassJsonMixin):
        name: str
        task: asyncio.Task = field(
            metadata=config(exclude=lambda task: isinstance(task, asyncio.Task))
        )

    async def serialize():
        task = asyncio.create_task(asyncio.sleep(0))
        try:
            return json.loads(Job("test", task).to_json())
        finally:
            await task

    try:
        result = asyncio.run(serialize())
    except TypeError as error:
        result = error

    assert result == {"name": "test"}
