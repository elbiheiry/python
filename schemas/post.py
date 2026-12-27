from pydantic import BaseModel, ConfigDict, StrictStr

class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: StrictStr
    content: StrictStr
    