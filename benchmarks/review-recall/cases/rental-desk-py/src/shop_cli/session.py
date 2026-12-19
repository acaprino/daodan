"""The client the commands use, built once per invocation."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from zoneinfo import ZoneInfo

from shop_cli.api_client import ApiClient, ApiError
from shop_cli.output import Format, fail
from shop_cli.profile import Profile

ClientFactory = Callable[[Profile], ApiClient]


def _default_factory(profile: Profile) -> ApiClient:
    return ApiClient(profile.server, profile.token)


class Session:
    factory: ClientFactory = _default_factory
    _profile: Profile | None = None

    @classmethod
    def profile(cls) -> Profile:
        if cls._profile is None:
            cls._profile = Profile.load()
            Format.zone = ZoneInfo(cls._profile.zone)
            Format.currency = cls._profile.currency
        return cls._profile

    @classmethod
    def reset(cls) -> None:
        cls._profile = None

    @classmethod
    def client(cls) -> ApiClient:
        return cls.factory(cls.profile())


@contextmanager
def api() -> Iterator[ApiClient]:
    """A client whose API errors end the command with a readable message."""
    client = Session.client()
    try:
        yield client
    except ApiError as exc:
        if exc.status == 401:
            fail(f"{exc.message} (rentdesk login)", code=3)
        if exc.status == 403:
            fail(f"not allowed: {exc.message}", code=4)
        if exc.status == 0:
            fail(exc.message, code=5)
        extra = ", ".join(f"{k}={v}" for k, v in exc.detail.items())
        fail(f"{exc.message}{f' [{extra}]' if extra else ''}", code=2)
