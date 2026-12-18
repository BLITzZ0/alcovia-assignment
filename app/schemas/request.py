from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Literal
from app.core.tool_registry import TOOLS
from app.core.exceptions import ToolException

class ToolRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    caller_id: str = Field(min_length=1)
    role: Literal["teen", "parent", "coach"]
    args: dict[str, str]

    @field_validator("caller_id")
    @classmethod
    def validate_caller(cls, value):
        if not value.strip():
            raise ValueError("Caller ID cannot be empty.")
        return value.strip()


    def validate_args(self, tool_name):
        tool = next(t for t in TOOLS if t["name"] == tool_name)

        schema = tool["parameters"]
        allowed = set(schema["properties"])
        required = set(schema["required"])
        provided = set(self.args)

        if provided - allowed:
            raise ToolException(
                "invalid_request",
                "Unexpected arguments provided."
            )

        if required - provided:
            raise ToolException(
                "invalid_request",
                "Missing required arguments."
            )