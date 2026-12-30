"""Setting and testing the webhook, for administrators."""
from fastapi import APIRouter, Depends, HTTPException, Request

from auth.dependencies import require_admin
from webhook.events import test_event
from webhook.model import WebhookInput, WebhookView
from webhook.sender import WebhookFailed
from webhook.store import WebhookRejected

router = APIRouter(prefix="/api/settings/webhook", dependencies=[Depends(require_admin)])


def _view(request: Request) -> WebhookView | None:
    view = request.app.state.webhook_store.view()
    return view and view.model_copy(update={"last_error": request.app.state.webhook_sender.last_error})


@router.get("", response_model=WebhookView | None)
def read_webhook(request: Request) -> WebhookView | None:
    return _view(request)


@router.put("", response_model=WebhookView)
def change_webhook(request: Request, wanted: WebhookInput) -> WebhookView:
    try:
        request.app.state.webhook_store.save(wanted)
    except WebhookRejected as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    request.app.state.webhook_sender.last_error = None
    return _view(request)


@router.delete("", status_code=204)
def delete_webhook(request: Request) -> None:
    request.app.state.webhook_store.delete()
    request.app.state.webhook_sender.last_error = None


@router.post("/test", status_code=204)
async def send_test(request: Request) -> None:
    sender = request.app.state.webhook_sender
    try:
        await sender.send(test_event(sender.link))
    except WebhookFailed as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
