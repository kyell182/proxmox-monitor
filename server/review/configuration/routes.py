"""The reviewer on the settings page."""

from fastapi import APIRouter, Depends, HTTPException, Request

from actions.rules.planning import Refusal
from assistant.chat_client import ChatError
from auth.dependencies import require_admin
from review.configuration.model import ReviewInput, ReviewView
from review.configuration.setting import ReviewSetting
from review.reviewer import ModelReviewer, UnreadableReview

router = APIRouter(prefix="/api/settings/review", dependencies=[Depends(require_admin)])

UNREADABLE = "Het model antwoordde niet op de gevraagde manier. Kies een ander (sterker) model."
TEST_SUBJECT = {"vragen_van_de_gebruiker": ["zet machine test aan"],
                "voorstel": {"soort": "power", "namen": ["test"], "script": ""}}


def _setting(request: Request) -> ReviewSetting:
    return request.app.state.review_gate.setting


@router.get("", response_model=ReviewView)
def read_review(setting: ReviewSetting = Depends(_setting)) -> ReviewView:
    return setting.view()


@router.put("", response_model=ReviewView)
def change_review(wanted: ReviewInput, setting: ReviewSetting = Depends(_setting)) -> ReviewView:
    try:
        setting.change(wanted)
    except Refusal as refusal:
        raise HTTPException(status_code=422, detail=str(refusal)) from refusal
    return setting.view()


@router.post("/test", status_code=204)
async def test_review(wanted: ReviewInput, setting: ReviewSetting = Depends(_setting)) -> None:
    client = None
    try:
        found = setting.resolve(wanted)
        client = setting.provider.connect(found)
        await ModelReviewer(client, found.model).review(TEST_SUBJECT)
    except (Refusal, ChatError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except UnreadableReview as error:
        raise HTTPException(status_code=422, detail=UNREADABLE) from error
    finally:
        if client:
            await client.close()
