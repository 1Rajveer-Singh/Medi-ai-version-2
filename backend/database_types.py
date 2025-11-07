"""
Database type compatibility for SQLite and PostgreSQL
"""
from sqlalchemy import Text
from sqlalchemy.dialects.postgresql import JSONB, ARRAY, INET
from sqlalchemy.types import TypeDecorator, String
import json


class JSONBCompat(TypeDecorator):
    """
    JSONB type that falls back to TEXT for SQLite
    """
    impl = Text
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(JSONB())
        else:
            return dialect.type_descriptor(Text())

    def process_bind_param(self, value, dialect):
        if value is not None and dialect.name != 'postgresql':
            return json.dumps(value)
        return value

    def process_result_value(self, value, dialect):
        if value is not None and dialect.name != 'postgresql':
            return json.loads(value)
        return value


class ARRAYCompat(TypeDecorator):
    """
    ARRAY type that falls back to TEXT (comma-separated) for SQLite
    """
    impl = Text
    cache_ok = True

    def __init__(self, item_type=String):
        self.item_type = item_type
        super().__init__()

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(ARRAY(self.item_type))
        else:
            return dialect.type_descriptor(Text())

    def process_bind_param(self, value, dialect):
        if value is not None and dialect.name != 'postgresql':
            return json.dumps(value)
        return value

    def process_result_value(self, value, dialect):
        if value is not None and dialect.name != 'postgresql':
            return json.loads(value)
        return value


class INETCompat(TypeDecorator):
    """
    INET type that falls back to String for SQLite
    """
    impl = String(50)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(INET())
        else:
            return dialect.type_descriptor(String(50))
