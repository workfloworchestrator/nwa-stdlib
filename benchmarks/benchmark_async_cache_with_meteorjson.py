import asyncio

try:
    import meteorjson
except Exception as e:
    print(f"You'll need meteorjson to execute this. Error: {e}")  # noqa: T201
import logging

import structlog
from redis.asyncio import Redis as AIORedis
from shared import REPEAT, get_big_dict, timeit

from nwastdlib.asyncio_cache import cached_result

cache: AIORedis = AIORedis(host="127.0.0.1", port=6379)

logger = structlog.get_logger(__name__)
structlog.configure(wrapper_class=structlog.make_filtering_bound_logger(logging.ERROR))


class MeteorjsonSerializer:
    """A class that implements a simple JSON serializer/deserializer."""

    @staticmethod
    def deserialize(data):
        return meteorjson.loads(data)

    @staticmethod
    def serialize(data):
        return meteorjson.dumps(data)


@cached_result(cache, "test-suite", None, "meteorjson", expiry_seconds=2000, serializer=MeteorjsonSerializer)
async def meteorjson_without_checksum_results():
    return await get_big_dict()


@timeit
async def time_meteorjson_without_checksum_results():
    for _ in range(0, REPEAT):
        await meteorjson_without_checksum_results()


@cached_result(
    cache, "test-suite", "SECRETKEY", "secure-meteorjson", expiry_seconds=2000, serializer=MeteorjsonSerializer
)
async def meteorjson_with_checksum_results():
    return await get_big_dict()


@timeit
async def time_meteorjson_with_checksum_results():
    for _ in range(0, REPEAT):
        await meteorjson_with_checksum_results()


loop = asyncio.get_event_loop()
# warm the cache:
loop.run_until_complete(meteorjson_without_checksum_results())
loop.run_until_complete(time_meteorjson_without_checksum_results())
# warm the cache:
loop.run_until_complete(meteorjson_with_checksum_results())
loop.run_until_complete(time_meteorjson_with_checksum_results())
loop.close()
