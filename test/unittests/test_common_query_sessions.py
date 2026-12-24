"""Common-query how-tos of several sessions, driven by bus messages."""
from unittest.mock import MagicMock, patch

import pytest
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_skill_wikihow import WikiHowSkill
from ovos_utils.fakebus import FakeBus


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


def _query(skill, session_id, phrase):
    _emit(skill, "question:query", session_id, {"phrase": phrase, "lang": "en-US"})


def _select(skill, session_id, phrase):
    _emit(skill, "question:action.test.wikihow", session_id,
          {"phrase": phrase, "answer": "intro", "skill_id": "test.wikihow"})


def test_query_of_another_session_keeps_a_pending_result(skill):
    _query(skill, "kitchen", "how to boil an egg")
    _query(skill, "office", "how to tie a tie")
    _select(skill, "kitchen", "how to boil an egg")
    assert skill.errors == []
    assert _steps(skill) == ["First, how to boil an egg.", "Then wait."]


def test_selected_result_is_read(skill):
    _query(skill, "kitchen", "how to boil an egg")
    _select(skill, "kitchen", "how to boil an egg")
    assert skill.errors == []
    assert _steps(skill) == ["First, how to boil an egg.", "Then wait."]
    assert skill.session_results == {}


def test_old_unselected_result_is_removed(skill):
    with patch("ovos_skill_wikihow.time") as clock:
        clock.monotonic.return_value = 1000
        _query(skill, "lost", "how to boil an egg")
        _query(skill, "reading", "how to boil an egg")
        skill.session_results["reading"]["selected"] = True
        clock.monotonic.return_value += skill.PENDING_RESULT_SECONDS
        _query(skill, "office", "how to tie a tie")
        assert set(skill.session_results) == {"lost", "reading", "office"}
        clock.monotonic.return_value += 1
        _query(skill, "kitchen", "how to tie a tie")
    assert set(skill.session_results) == {"reading", "office", "kitchen"}
