"""Shared fields for versioned opening-knowledge contracts."""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

Identifier = Annotated[str, Field(pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')]
Uci = Annotated[str, Field(pattern=r'^[a-h][1-8][a-h][1-8][qrbn]?$')]
Text = Annotated[str, Field(max_length=12000)]


class Record(BaseModel):
    model_config = ConfigDict(extra='forbid')
