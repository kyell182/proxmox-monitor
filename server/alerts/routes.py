"""The API for the alert rules and the mail server, for administrators."""
from fastapi import APIRouter, Depends, HTTPException, Request

from alerts.channels.mail_store import MailRejected
from alerts.channels.smtp import MailFailed
from alerts.model import AlertRule, AlertRuleInput, MailServerInput, MailServerView, TestMail
from auth.dependencies import require_admin

router = APIRouter(prefix="/api/settings/alerts", dependencies=[Depends(require_admin)])

GONE = "Deze regel bestaat niet meer"


def _found(result):
    if result is None or result is False:
        raise HTTPException(status_code=404, detail=GONE)
    return result


def _mail_view(request: Request) -> MailServerView | None:
    view = request.app.state.mail_store.view()
    return view and view.model_copy(update={"last_error": request.app.state.mailer.last_error})


@router.get("/mail", response_model=MailServerView | None)
def read_mail(request: Request) -> MailServerView | None:
    return _mail_view(request)


@router.put("/mail", response_model=MailServerView)
def change_mail(request: Request, wanted: MailServerInput) -> MailServerView:
    try:
        request.app.state.mail_store.save(wanted)
    except MailRejected as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    request.app.state.mailer.last_error = None
    return _mail_view(request)


@router.post("/mail/test", status_code=204)
async def send_test(request: Request, wanted: TestMail) -> None:
    try:
        await request.app.state.mailer.send_test(wanted.recipient)
    except MailFailed as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@router.get("/rules", response_model=list[AlertRule])
def list_rules(request: Request) -> list[AlertRule]:
    return request.app.state.rule_store.all()


@router.post("/rules", response_model=AlertRule, status_code=201)
def add_rule(request: Request, wanted: AlertRuleInput) -> AlertRule:
    return request.app.state.rule_store.add(wanted)


@router.put("/rules/{rule_id}", response_model=AlertRule)
def change_rule(request: Request, rule_id: str, wanted: AlertRuleInput) -> AlertRule:
    return _found(request.app.state.rule_store.change(rule_id, wanted))


@router.delete("/rules/{rule_id}", status_code=204)
def delete_rule(request: Request, rule_id: str) -> None:
    _found(request.app.state.rule_store.delete(rule_id))
