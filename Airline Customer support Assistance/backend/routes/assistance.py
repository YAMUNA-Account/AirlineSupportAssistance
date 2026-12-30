
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.services.assistance_services import get_assistant_response


router = APIRouter(
    prefix="/assistant",
    tags=["AI Assistant"]
)


class AssistantRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=2000
    )


class AssistantResponse(BaseModel):
    answer: str


@router.post("/ask", response_model=AssistantResponse)
def ask_assistant(request: AssistantRequest):

    try:
        answer = get_assistant_response(request.question)

        return AssistantResponse(answer=answer)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as exc:
        print(f"Assistant error: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )
