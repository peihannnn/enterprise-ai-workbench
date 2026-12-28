from typing import Literal
from pydantic import BaseModel

class Recommendation(BaseModel):
    action: Literal["approve", "hold", "investigate"]
    reason: str

if __name__ == "__main__":
    text = '{"action": "hold", "reason": "Billed 12, received 10"}'

    result = Recommendation.model_validate_json(text)

    print(result.action)
    