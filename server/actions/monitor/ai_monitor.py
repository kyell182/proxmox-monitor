"""What an AI may read and propose about the monitor's own settings. No e-mail address passes through it."""

from typing import TYPE_CHECKING

from pydantic import ValidationError

from actions.monitor.alert_rule import RuleWish, plan_rule_change
from actions.monitor.settings import MonitorSettings
from actions.monitor.thresholds import ThresholdWish, plan_thresholds
from actions.rules.planning import Refusal
from review.asking import Asking

if TYPE_CHECKING:
    from actions.proposal.service import ActionService

WAITING = "Er is nog niets veranderd. Een beheerder moet dit binnen 10 minuten goedkeuren in de webpagina, op de kaart onder Assistent."
PLANNERS = {RuleWish: plan_rule_change, ThresholdWish: plan_thresholds}


class AiMonitor:
    def __init__(self, service: "ActionService", asked_by: str, asking: Asking | None = None) -> None:
        self._service = service
        self._asked_by = asked_by
        self._asking = asking

    async def overview(self) -> dict:
        monitor = self._monitor()
        names = {site.id: site.name for site in monitor.sites()}
        return {
            "grenzen": monitor.thresholds.get().model_dump(by_alias=True),
            "meldregels": [
                {"naam": rule.name, "soorten": rule.reasons, "locaties": [names.get(id, id) for id in rule.site_ids] or "alle",
                 "tags": rule.tags, "naMinuten": rule.delay_minutes, "aan": rule.is_enabled, "webhook": rule.use_webhook,
                 "aantalOntvangers": len(rule.recipients)}
                for rule in monitor.rules.all()
            ],
        }

    async def propose_rule(self, naam: str, soorten: list[str], locaties: list[str] | None = None,
                           tags: list[str] | None = None, na_minuten: int = 5, ook_opgelost: bool = True,
                           mail: bool = True, webhook: bool = False, aan: bool = True) -> dict:
        values = {"name": naam, "reasons": soorten, "locations": locaties or [], "tags": tags or [],
                  "delay_minutes": na_minuten, "send_resolved": ook_opgelost, "mail": mail, "webhook": webhook, "enabled": aan}
        return await self.propose(_checked(RuleWish, values))

    async def propose_thresholds(self, geheugen_procent: int | None = None, opslag_procent: int | None = None) -> dict:
        values = {"memory_percent": geheugen_procent, "storage_percent": opslag_procent}
        return await self.propose(_checked(ThresholdWish, values))

    async def propose(self, wish: RuleWish | ThresholdWish) -> dict:
        planned = await PLANNERS[type(wish)](wish, self._monitor())
        proposal = await self._service.add(planned, self._asked_by, asking=self._asking)
        return {"voorstel": proposal.model_dump(by_alias=True), "letOp": WAITING}

    def _monitor(self) -> MonitorSettings:
        if self._service.reach.monitor is None:
            raise Refusal("Deze monitor bewaart geen instellingen (DATA_DIR).")
        return self._service.reach.monitor


def _checked(wish_type, values: dict):
    try:
        return wish_type(**values)
    except ValidationError as error:
        raise Refusal("Ongeldige waarde: kies bestaande soorten problemen en percentages van 50 tot 100.") from error
