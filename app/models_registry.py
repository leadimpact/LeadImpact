"""Imports every module's models so `Base.metadata` is complete (Alembic, tests)."""

from core.models import Base
from modules.academics import models as academics
from modules.admissions import models as admissions
from modules.finance import models as finance
from modules.identity import models as identity

__all__ = ["Base", "academics", "admissions", "finance", "identity"]
