from enum import Enum


class Decision(str, Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    HITL = "HITL"
    LOG_ALLOW = "LOG_ALLOW"


class ToolType(str, Enum):
    DATABASE_DELETE = "database.delete"
    DATABASE_READ = "database.read"

    EMAIL_SEND = "email.send"

    FILE_READ = "filesystem.read"