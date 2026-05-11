from pydantic import BaseModel
from typing import Optional

class ProfileResponse(BaseModel):
    profile_picture_url: Optional[str]

    model_config = {"from_attributes": True}
