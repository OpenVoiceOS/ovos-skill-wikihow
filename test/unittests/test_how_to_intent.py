"""The wikihow.intent handler, driven by its bus message."""
from unittest.mock import MagicMock

import pytest
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_utils.fakebus import FakeBus

from ovos_skill_wikihow import WikiHowSkill


@pytest.fixture
def skill():
    skill = WikiHowSkill(bus=FakeBus(), skill_id="test.wikihow")
    skill.gui = MagicMock()
    skill.speak = MagicMock()
    skill.speak_dialog = MagicMock()
    skill.get_how_to = lambda query, num=1: {
        "title": query, "intro": f"About {query}.",
        "steps": [{"summary": f"First, {query}.", "description": "", "picture": None},
                  {"summary": "Then wait.", "description": "", "picture": None}]}
    skill.errors = []
    skill.bus.on("mycroft.skill.handler.error",
                 lambda m: skill.errors.append(m.data["exception"]))
    yield skill
    skill.default_shutdown()


def _emit(skill, msg_type, session_id, data=None):
    skill.bus.emit(Message(msg_type, data or {},
                           {"session": Session(session_id).serialize()}))


def _steps(skill):
    return [call.args[1]["step"] for call in skill.speak_dialog.call_args_list]


XFAIL = pytest.mark.xfail(strict=True, raises=AssertionError,
                          reason="ovos-skill-wikihow#144")


@XFAIL
@pytest.mark.parametrize("session_id", ["default", "satellite"])
def test_intent_reads_every_step(skill, session_id):
    _emit(skill, "test.wikihow:wikihow", session_id, {"query": "boil an egg"})
    assert skill.errors == []
    assert _steps(skill) == ["First, boil an egg.", "Then wait."]
    assert skill.session_results == {}


@XFAIL
def test_stop_ends_an_intent_how_to(skill):
    skill.speak_dialog.side_effect = lambda *args, **kwargs: _emit(
        skill, "test.wikihow.stop", "satellite")
    _emit(skill, "test.wikihow:wikihow", "satellite", {"query": "boil an egg"})
    assert skill.errors == []
    assert _steps(skill) == ["First, boil an egg."]


def test_intent_without_result_speaks_failure(skill):
    skill.get_how_to = lambda query, num=1: None
    _emit(skill, "test.wikihow:wikihow", "satellite", {"query": "boil an egg"})
    assert skill.errors == []
    skill.speak_dialog.assert_called_once_with("howto_failure")
