"""Looks, asks the AI and does what it says, until the system is installed or that will not happen."""

import asyncio
import logging
import time
from collections import Counter
from dataclasses import dataclass
from typing import Awaitable, Callable

import httpx

from actions.install.screen.answer import Step, parse_step
from actions.install.screen.console.keys import keys_for
from actions.install.screen.console.png import as_png
from actions.install.screen.console.rfb import Picture
from actions.install.screen.terminal_check import shows_terminal

MAX_STEPS = 250
MAX_SECONDS = 5400
MAX_FAILURES = 5
REMEMBERED = 15
# The same action on the same screen: after this often the AI is told so, after that it goes in circles.
SAID_AGAIN, IN_CIRCLES = 3, 8
# Seconds: after an action, while it is busy, and between two looks at whether the screen holds still.
AFTER_ACTION, WHILE_BUSY, STEADY_PAUSE = 2, 20, 3
STEADY_TRIES = 10
# What the AI is told when it calls a system ready that still has to run the script.
NOT_TYPED = ("not done yet: you still have to log in, open a terminal and type SCRIPTLINE with the key ret, "
             "also when the login screen is shown")
STOOD_IN = " (the monitor typed the real value in the clicked field: check that it is the right field)"
RUNNING = "not done yet: the line SCRIPTLINE has not finished, answer wait"
NO_TERMINAL = ("nothing was typed: no terminal is in front. Close the window that is (a browser, a welcome window) "
               "and open a terminal with ctrl-alt-t")
# Share of the screen that may differ: a blinking cursor or a clock.
STILL = 0.002
SAMPLE = 28

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Ending:
    done: bool
    reason: str = ""


def _changed(one: Picture, two: Picture) -> float:
    if (one.width, one.height) != (two.width, two.height):
        return 1.0
    spots = range(0, len(one.pixels), SAMPLE)
    return sum(one.pixels[at:at + 3] != two.pixels[at:at + 3] for at in spots) / len(spots)


class Pilot:
    def __init__(self, console, vision, instructions: str, secrets: dict[str, str],
                 pause: Callable[[float], Awaitable[None]] = asyncio.sleep,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self._console = console
        self._vision = vision
        self._instructions = instructions
        # What the AI names by a word and only the monitor knows.
        self._secrets = secrets
        self._pause = pause
        self._clock = clock
        self._history: list[str] = []
        self._tried: Counter = Counter()
        self._has_typed_line = False

    async def run(self, is_running: Callable[[], Awaitable[bool]],
                  reported: Callable[[], bool] | None = None) -> Ending:
        """With `reported` the end is what the machine reports, not what the AI thinks it sees."""
        began, failures = self._clock(), 0
        for number in range(1, MAX_STEPS + 1):
            if not await is_running():
                return Ending(False, "De VM is uitgezet of verwijderd.")
            if reported and reported():
                return Ending(True)
            if self._clock() - began > MAX_SECONDS:
                return Ending(False, "Het duurde te lang.")
            try:
                step = await self._next_step()
            except (ValueError, KeyError, IndexError, TypeError, OSError, httpx.HTTPError) as error:
                failures += 1
                if failures >= MAX_FAILURES:
                    return Ending(False, f"Het scherm lezen of de AI vragen lukte {failures} keer na elkaar niet ({error}).")
                await self._pause(WHILE_BUSY)
                continue
            failures = 0
            if step.done and reported:
                log.info("Stap %s: de AI noemt het klaar, maar het script heeft nog niet gemeld", number)
                self._history.append(f"{number}. {RUNNING if self._has_typed_line else NOT_TYPED}")
                await self._pause(WHILE_BUSY)
                continue
            if step.done or step.stuck:
                return Ending(step.done, "" if step.done else f"De AI weet niet verder: {step.why or step.screen}")
            # The words stand for the account and the script: what they are never reaches the log.
            log.info("Stap %s op '%s': klik=%s tekst=%r toetsen=%s wachten=%s (%s)", number, step.screen, step.click,
                     step.text, list(step.keys), step.wait, step.why)
            if self._goes_in_circles(number, step):
                return Ending(False, f"De AI doet op '{step.screen}' steeds hetzelfde en komt niet verder.")
            await self._carry_out(number, step)
        return Ending(False, "Te veel stappen nodig.")

    def _goes_in_circles(self, number: int, step: Step) -> bool:
        if step.wait:
            return False
        action = (step.screen, step.click, step.text, step.keys)
        self._tried[action] += 1
        if self._tried[action] == SAID_AGAIN:
            self._history.append(f"{number}. you did this on '{step.screen}' {SAID_AGAIN} times now: try something else")
        return self._tried[action] >= IN_CIRCLES

    async def _next_step(self) -> Step:
        picture = await self._steady()
        done = "\n".join(self._history[-REMEMBERED:]) or "nothing yet"
        # The user name can be read on the screen anyway, and knowing it the AI sees a field that is wrong.
        name = self._secrets.get("USERNAME")
        known = f"\nThe monitor types this for USERNAME: {name}" if name else ""
        words = f"{self._instructions}{known}\n\nWhat you did before (oldest first):\n{done}"
        return parse_step(await self._vision.ask(words, as_png(picture)))

    async def _steady(self) -> Picture:
        """A picture once the screen holds still, or after half a minute anyway."""
        before = await self._console.picture()
        for _ in range(STEADY_TRIES):
            await self._pause(STEADY_PAUSE)
            now = await self._console.picture()
            if _changed(before, now) < STILL:
                return now
            before = now
        return before

    async def _carry_out(self, number: int, step: Step) -> None:
        if step.wait:
            await self._pause(WHILE_BUSY)
            return
        if step.click:
            await self._console.click(*step.click)
        if self._needs_terminal(step.text) and not await shows_terminal(self._vision, await self._steady()):
            log.info("Stap %s: niets getypt, er staat geen terminal voor", number)
            self._history.append(f"{number}. on '{step.screen}': {NO_TERMINAL}")
            return
        keys = list(step.keys)
        if step.text:
            # A click in a filled field puts the cursor behind what is there, so everything is selected first.
            selecting = ["ctrl-a"] if step.click else []
            try:
                keys = [*selecting, *keys_for(self._secrets.get(step.text, step.text)), *keys]
            except ValueError:
                self._history.append(f"{number}. on '{step.screen}': that text cannot be typed")
                return
        await self._console.press(keys)
        self._has_typed_line = self._has_typed_line or step.text == "SCRIPTLINE"
        stood_in = STOOD_IN if step.text in self._secrets else ""
        self._history.append(
            f"{number}. on '{step.screen}': click={step.click} text={step.text!r}{stood_in} keys={list(step.keys)}")
        await self._pause(AFTER_ACTION)

    def _needs_terminal(self, text: str) -> bool:
        # Before the line the password goes into the installer and the login screen; after it only to sudo.
        return text == "SCRIPTLINE" or (text == "PASSWORD" and self._has_typed_line)
