from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ConnectionState(str, Enum):
    DISCONNECTED = "Disconnected"
    CONFIGURATION_REQUIRED = "Configuration required"
    CHECKING = "Checking credentials"
    CONNECTED = "Connected"
    UNSUPPORTED = "Unsupported"
    ERROR = "Connection error"


@dataclass(frozen=True)
class ConnectionResult:
    success: bool
    state: ConnectionState
    message: str
    account_name: Optional[str] = None


@dataclass(frozen=True)
class SendResult:
    success: bool
    message: str
    message_id: Optional[str] = None