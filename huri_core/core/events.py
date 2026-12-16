import logging
from dataclasses import asdict, dataclass
from typing import Any, Generic, Mapping, TypeVar

logger = logging.getLogger("ray.serve")

WireT = TypeVar("WireT", Mapping[str, Any], bytes)

STATUS_TOPIC = "huri.status"


@dataclass
class EventData(Generic[WireT]):
    """An event data must be derived from this class, and use @dataclass decorator.
    Or they can be bytes."""

    @classmethod
    def from_wire(cls, data: WireT) -> "EventData[WireT]":
        raise NotImplementedError

    def to_wire(self) -> WireT:
        raise NotImplementedError

    def summarize(self) -> str:
        cls = type(self).__name__
        return f"{cls}({self!r})"


def _safe_summary(event: EventData) -> str:
    """
    summarize() for logging, which must never be able to drop an event.
    """

    try:
        return event.summarize()
    except Exception:  # noqa: BLE001 - logging must not raise
        return f"<{type(event).__name__} summarize() failed>"


@dataclass
class JsonEvent(EventData[Mapping[str, Any]]):
    @classmethod
    def from_wire(cls, data: Mapping[str, Any]) -> "JsonEvent":
        return cls(**data)

    def to_wire(self) -> Mapping[str, Any]:
        return asdict(self)


@dataclass
class BytesEvent(EventData[bytes]):
    data: bytes

    @classmethod
    def from_wire(cls, data: bytes) -> "BytesEvent":
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError(
                f"{cls.__name__} needs a binary frame, not {type(data).__name__}"
            )
        return cls(data=data)

    def to_wire(self) -> bytes:
        return self.data

    def summarize(self) -> str:
        cls = type(self).__name__
        return f"{cls}(len:{len(self.data)})"
