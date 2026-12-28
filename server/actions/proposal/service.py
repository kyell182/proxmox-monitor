"""Proposing is open to an AI; approving is only called from the button of an administrator."""

import asyncio
import re
import secrets
import time
from contextlib import nullcontext
from typing import Callable

from actions.cluster.location import ActionSite
from actions.cluster.made_machines import MadeMachines
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.access import GuestAccess
from actions.install.answer_server import AnswerServer
from actions.install.desk import InstallDesk
from actions.proposal.accounts import Account, make_accounts, personal_result
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.model import AccountView, Approved, Proposal, Result
from actions.proposal.reach import Reach
from actions.proposal.store import ProposalStore
from actions.rules.limits import MIN_PASSWORD_LENGTH, USERNAME_PATTERN
from actions.rules.planning import Refusal
from review.asking import Asking
from review.gate import ReviewGate

VALID_SECONDS = 600
MAX_WAITING = 20
INTERRUPTED = "De monitor is herstart terwijl dit liep. Kijk in Proxmox wat er al gebeurd is."
# Proxmox only hands out the next free number once the machine before it exists.
MAKES_MACHINES = ("clone", "container", "vm", "iso", "autoinstall")


def _check_password(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise Refusal(f"Kies een wachtwoord van minstens {MIN_PASSWORD_LENGTH} tekens.")
    # A line break would let the password set that of another user too.
    if not password.isprintable():
        raise Refusal("Een wachtwoord mag geen regeleinden of andere stuurtekens bevatten.")


def _install_desk(url: str) -> InstallDesk | None:
    # The monitor listens on the port of the address it hands out.
    return InstallDesk(url, AnswerServer(int(url.rsplit(":", 1)[1]))) if url else None


def expired(proposal: Proposal, now: float) -> Proposal:
    if proposal.state != "waiting" or now - proposal.created_at <= VALID_SECONDS:
        return proposal
    return proposal.model_copy(update={"state": "expired"})


class ActionService:
    def __init__(self, writer: ProxmoxWriter, store: ProposalStore, now: Callable[[], float] = time.time,
                 access: GuestAccess | None = None, site: ActionSite | None = None,
                 announce: Callable[[Proposal], None] | None = None, reach: Reach = Reach(),
                 review: ReviewGate | None = None) -> None:
        self.reach = reach
        self._review = review
        self._announce = announce
        self.writer = writer
        self.installs = _install_desk(writer.install_url)
        self.site = site
        self.access = access or GuestAccess()
        self._store = store
        self.made = MadeMachines(store.database)
        self._now = now
        self._running: set[asyncio.Task] = set()
        self._new_numbers = asyncio.Lock()
        self._close_interrupted()

    def _close_interrupted(self) -> None:
        """A proposal that was being carried out when the monitor stopped, is never finished any more."""
        for proposal in self._store.running():
            unfinished = proposal.names[len(proposal.results):][:1]
            proposal.results += [Result(name=name, ok=False, message=INTERRUPTED) for name in unfinished]
            proposal.state = "failed"
            self._store.save(proposal)

    async def add(self, planned: dict, asked_by: str, location: str = "", asking: Asking | None = None) -> Proposal:
        """Keeps what was planned until a person decides. Changes nothing in Proxmox."""
        self._check_room(planned)
        proposal = Proposal(id=secrets.token_urlsafe(9), asked_by=asked_by, location=location, created_at=int(self._now()),
                            needs_password=planned["action"].needs_password,
                            allows_username=planned["action"].allows_username,
                            steps=getattr(planned["action"], "steps", []), **planned)
        if self._review:
            proposal = await self._review.judged(proposal, asking)
        self._store.add(proposal)
        if proposal.state == "blocked":
            raise Refusal(self._review.blocked_message(proposal.review))
        if self._announce:
            self._announce(proposal)
        return proposal

    def _check_room(self, planned: dict) -> None:
        most = self.writer.limits.machines
        if len(planned["names"]) > most:
            raise Refusal(f"Hoogstens {most} machines per voorstel. Een beheerder stelt dit in onder Instellingen → AI.")
        if sum(proposal.state == "waiting" for proposal in self.recent()) >= MAX_WAITING:
            raise Refusal("Er wachten al te veel voorstellen. Keur ze eerst goed of af.")

    def recent(self) -> list[Proposal]:
        return [expired(proposal, self._now()) for proposal in self._store.recent()]

    def get(self, proposal_id: str) -> Proposal:
        proposal = self._store.get(proposal_id)
        if proposal is None:
            raise Refusal("Dit voorstel bestaat niet.")
        return expired(proposal, self._now())

    def reject(self, proposal_id: str) -> None:
        self._claim(proposal_id, "rejected")

    def approve(self, proposal_id: str, approved_by: str, answers: Answers | None = None) -> Approved:
        """Starts making exactly what was proposed. Works once, and only while it is fresh."""
        if self._review:
            self._review.require_passed(self.get(proposal_id))
        answers = self.checked(self.get(proposal_id), answers or Answers())
        accounts = make_accounts(self.get(proposal_id).names, answers.usernames) if answers.per_machine else []
        proposal = self._claim(proposal_id, "running").model_copy(update={"state": "running", "approved_by": approved_by})
        self._store.save(proposal)
        task = asyncio.create_task(self._make(proposal, answers, accounts))
        self._running.add(task)
        task.add_done_callback(self._running.discard)
        shown = [AccountView(machine=one.machine, username=one.username, password=one.password) for one in accounts]
        return Approved(**proposal.model_dump(), accounts=shown)

    async def finish(self) -> None:
        await asyncio.gather(*self._running)

    async def close(self) -> None:
        for task in self._running:
            task.cancel()
        if self.installs:
            await self.installs.close()
        await self.writer.close()

    @staticmethod
    def checked(proposal: Proposal, answers: Answers) -> Answers:
        """What was typed, refused or tidied up. Root as username is the same as none."""
        if proposal.confirm_name and answers.confirm_name.strip() != proposal.confirm_name:
            raise Refusal(f"Typ '{proposal.confirm_name}' om dit te bevestigen.")
        if answers.per_machine:
            if not proposal.allows_username:
                raise Refusal("Een account per machine kan alleen bij nieuwe machines die de monitor inricht.")
            # What was typed for one account does not count then.
            return answers.model_copy(update={"username": "", "password": "", "root_password": ""})
        username = answers.username.strip()
        username = "" if username == "root" else username
        # Without a username the first password is already that of root.
        root_password = answers.root_password if username else ""
        if proposal.needs_password:
            _check_password(answers.password)
        if root_password:
            _check_password(root_password)
        if username and not (proposal.allows_username and re.fullmatch(USERNAME_PATTERN, username)):
            raise Refusal("Een gebruikersnaam kan alleen bij een nieuwe machine: kleine letters, cijfers, - en _, "
                          "en niet beginnend met een cijfer.")
        if proposal.requires_username and not username:
            raise Refusal("Kies een gebruikersnaam (niet root): met root kun je op deze VM niet inloggen.")
        return answers.model_copy(update={"username": username, "root_password": root_password})

    def _claim(self, proposal_id: str, state: str) -> Proposal:
        proposal = self.get(proposal_id)
        if proposal.state != "waiting" or not self._store.claim(proposal_id, state):
            raise Refusal("Dit voorstel wacht niet meer op een beslissing.")
        return proposal

    async def _make(self, proposal: Proposal, answers: Answers, accounts: list[Account]) -> None:
        # One after the other: Proxmox hands out the next free number only when the last one exists.
        for position, name in enumerate(proposal.names):
            async with self._new_numbers if proposal.action.kind in MAKES_MACHINES else nullcontext():
                if accounts:
                    result = await self._make_one(proposal, position, accounts[position].answers(answers))
                    result = await personal_result(result, accounts[position], proposal.action, self.writer)
                else:
                    result = await self._make_one(proposal, position, answers)
                proposal.results.append(result)
                proposal.step = ""
            self._store.save(proposal)
            if not proposal.results[-1].ok:
                break
        proposal.state = "done" if all(result.ok for result in proposal.results) else "failed"
        self._store.save(proposal)

    def _tell(self, proposal: Proposal, step: str) -> None:
        proposal.step = step
        self._store.save(proposal)

    async def _make_one(self, proposal: Proposal, position: int, answers: Answers) -> Result:
        name, vmid = proposal.names[position], None
        try:
            vmid = await proposal.action.target(self.writer, position)
            backend = Backend(self.writer, self.access, self.made, self.reach, lambda step: self._tell(proposal, step), self.installs)
            outcome = await proposal.action.run(backend, vmid, name, answers)
        except Exception as error:  # Whatever goes wrong must end up on the screen, not vanish with the task.
            return Result(name=name, vmid=vmid, ok=False, message=str(error), output=getattr(error, "output", ""))
        return Result(name=name, vmid=vmid, ok=True, message=" ".join(outcome.warnings), output=outcome.output,
                      console=outcome.console, address=outcome.address)
