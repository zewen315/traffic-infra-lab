from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Empty(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class PrefixRequest(_message.Message):
    __slots__ = ("prefix_cidr",)
    PREFIX_CIDR_FIELD_NUMBER: _ClassVar[int]
    prefix_cidr: str
    def __init__(self, prefix_cidr: _Optional[str] = ...) -> None: ...

class LatencyEntry(_message.Message):
    __slots__ = ("prefix_cidr", "pop_id", "latency_ms")
    PREFIX_CIDR_FIELD_NUMBER: _ClassVar[int]
    POP_ID_FIELD_NUMBER: _ClassVar[int]
    LATENCY_MS_FIELD_NUMBER: _ClassVar[int]
    prefix_cidr: str
    pop_id: str
    latency_ms: float
    def __init__(self, prefix_cidr: _Optional[str] = ..., pop_id: _Optional[str] = ..., latency_ms: _Optional[float] = ...) -> None: ...

class LatencyList(_message.Message):
    __slots__ = ("entries",)
    ENTRIES_FIELD_NUMBER: _ClassVar[int]
    entries: _containers.RepeatedCompositeFieldContainer[LatencyEntry]
    def __init__(self, entries: _Optional[_Iterable[_Union[LatencyEntry, _Mapping]]] = ...) -> None: ...
