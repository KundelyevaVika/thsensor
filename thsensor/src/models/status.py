from models.base import BaseModel, Field
from models.validators import iso8601

class Status(BaseModel):
    dt: str = Field(default=None, type=str, optional=True)
    status: str = Field(type=str)

    def check_status(self, value):
        if value not in ('online', 'sleeping', 'offline'):
            raise ValueError(f"Invalid status '{value}'")