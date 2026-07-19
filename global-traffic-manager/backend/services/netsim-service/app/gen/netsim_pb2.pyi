from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Empty(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class Pop(_message.Message):
    __slots__ = ("pop_id", "region", "ip_address", "max_rps", "health")
    POP_ID_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    IP_ADDRESS_FIELD_NUMBER: _ClassVar[int]
    MAX_RPS_FIELD_NUMBER: _ClassVar[int]
    HEALTH_FIELD_NUMBER: _ClassVar[int]
    pop_id: str
    region: str
    ip_address: str
    max_rps: int
    health: str
    def __init__(self, pop_id: _Optional[str] = ..., region: _Optional[str] = ..., ip_address: _Optional[str] = ..., max_rps: _Optional[int] = ..., health: _Optional[str] = ...) -> None: ...

class PopList(_message.Message):
    __slots__ = ("pops",)
    POPS_FIELD_NUMBER: _ClassVar[int]
    pops: _containers.RepeatedCompositeFieldContainer[Pop]
    def __init__(self, pops: _Optional[_Iterable[_Union[Pop, _Mapping]]] = ...) -> None: ...

class Asn(_message.Message):
    __slots__ = ("asn", "name")
    ASN_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    asn: str
    name: str
    def __init__(self, asn: _Optional[str] = ..., name: _Optional[str] = ...) -> None: ...

class AsnList(_message.Message):
    __slots__ = ("asns",)
    ASNS_FIELD_NUMBER: _ClassVar[int]
    asns: _containers.RepeatedCompositeFieldContainer[Asn]
    def __init__(self, asns: _Optional[_Iterable[_Union[Asn, _Mapping]]] = ...) -> None: ...

class PeeringSession(_message.Message):
    __slots__ = ("asn", "pop_id", "max_bps")
    ASN_FIELD_NUMBER: _ClassVar[int]
    POP_ID_FIELD_NUMBER: _ClassVar[int]
    MAX_BPS_FIELD_NUMBER: _ClassVar[int]
    asn: str
    pop_id: str
    max_bps: int
    def __init__(self, asn: _Optional[str] = ..., pop_id: _Optional[str] = ..., max_bps: _Optional[int] = ...) -> None: ...

class PeeringList(_message.Message):
    __slots__ = ("sessions",)
    SESSIONS_FIELD_NUMBER: _ClassVar[int]
    sessions: _containers.RepeatedCompositeFieldContainer[PeeringSession]
    def __init__(self, sessions: _Optional[_Iterable[_Union[PeeringSession, _Mapping]]] = ...) -> None: ...

class AsLink(_message.Message):
    __slots__ = ("asn_a", "asn_b")
    ASN_A_FIELD_NUMBER: _ClassVar[int]
    ASN_B_FIELD_NUMBER: _ClassVar[int]
    asn_a: str
    asn_b: str
    def __init__(self, asn_a: _Optional[str] = ..., asn_b: _Optional[str] = ...) -> None: ...

class AsLinkList(_message.Message):
    __slots__ = ("links",)
    LINKS_FIELD_NUMBER: _ClassVar[int]
    links: _containers.RepeatedCompositeFieldContainer[AsLink]
    def __init__(self, links: _Optional[_Iterable[_Union[AsLink, _Mapping]]] = ...) -> None: ...

class Prefix(_message.Message):
    __slots__ = ("cidr", "asn")
    CIDR_FIELD_NUMBER: _ClassVar[int]
    ASN_FIELD_NUMBER: _ClassVar[int]
    cidr: str
    asn: str
    def __init__(self, cidr: _Optional[str] = ..., asn: _Optional[str] = ...) -> None: ...

class PrefixList(_message.Message):
    __slots__ = ("prefixes",)
    PREFIXES_FIELD_NUMBER: _ClassVar[int]
    prefixes: _containers.RepeatedCompositeFieldContainer[Prefix]
    def __init__(self, prefixes: _Optional[_Iterable[_Union[Prefix, _Mapping]]] = ...) -> None: ...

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

class PrefixRequest(_message.Message):
    __slots__ = ("prefix_cidr",)
    PREFIX_CIDR_FIELD_NUMBER: _ClassVar[int]
    prefix_cidr: str
    def __init__(self, prefix_cidr: _Optional[str] = ...) -> None: ...

class TrafficEntry(_message.Message):
    __slots__ = ("prefix_cidr", "current_rps", "peak_rps", "peak_hour_utc", "overridden")
    PREFIX_CIDR_FIELD_NUMBER: _ClassVar[int]
    CURRENT_RPS_FIELD_NUMBER: _ClassVar[int]
    PEAK_RPS_FIELD_NUMBER: _ClassVar[int]
    PEAK_HOUR_UTC_FIELD_NUMBER: _ClassVar[int]
    OVERRIDDEN_FIELD_NUMBER: _ClassVar[int]
    prefix_cidr: str
    current_rps: float
    peak_rps: float
    peak_hour_utc: int
    overridden: bool
    def __init__(self, prefix_cidr: _Optional[str] = ..., current_rps: _Optional[float] = ..., peak_rps: _Optional[float] = ..., peak_hour_utc: _Optional[int] = ..., overridden: _Optional[bool] = ...) -> None: ...

class TrafficList(_message.Message):
    __slots__ = ("entries",)
    ENTRIES_FIELD_NUMBER: _ClassVar[int]
    entries: _containers.RepeatedCompositeFieldContainer[TrafficEntry]
    def __init__(self, entries: _Optional[_Iterable[_Union[TrafficEntry, _Mapping]]] = ...) -> None: ...

class ScenarioRequest(_message.Message):
    __slots__ = ("action", "pop_id", "status", "prefix_cidr", "override_rps")
    ACTION_FIELD_NUMBER: _ClassVar[int]
    POP_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    PREFIX_CIDR_FIELD_NUMBER: _ClassVar[int]
    OVERRIDE_RPS_FIELD_NUMBER: _ClassVar[int]
    action: str
    pop_id: str
    status: str
    prefix_cidr: str
    override_rps: float
    def __init__(self, action: _Optional[str] = ..., pop_id: _Optional[str] = ..., status: _Optional[str] = ..., prefix_cidr: _Optional[str] = ..., override_rps: _Optional[float] = ...) -> None: ...

class ScenarioResponse(_message.Message):
    __slots__ = ("status",)
    STATUS_FIELD_NUMBER: _ClassVar[int]
    status: str
    def __init__(self, status: _Optional[str] = ...) -> None: ...
