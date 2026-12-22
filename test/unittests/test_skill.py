"""
Unit tests for WikiHowSkill.

Uses FakeBus and a stubbed WikiHow backend -- no network, no OVOS daemon.
"""
import json
import unittest
from unittest.mock import MagicMock

import pytest
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_utils.fakebus import FakeBus


def _make_skill():
    from ovos_skill_wikihow import WikiHowSkill
    skill = WikiHowSkill(bus=FakeBus(), skill_id="test.wikihow")
    skill.wikihow = MagicMock()
    return skill


class TestSkillInit(unittest.TestCase):
    def test_keyword_matcher_registered_for_en(self):
        skill = _make_skill()
        self.assertIn("en", skill.kw_matchers)


class TestExtractKeyword(unittest.TestCase):
    def test_extracts_query_from_how_to_utterance(self):
        skill = _make_skill()
        self.assertEqual(skill.extract_keyword("how do i make coffee", "en-US"),
                         "make coffee")

    def test_extracts_query_from_polite_how_to_openers(self):
        # OpenVoiceOS/ovos-skill-wikihow#92: polite openers like "could you
        # please tell me how to X" fell through un-anchored, so the CQ
        # keyword extractor never even considered them.
        skill = _make_skill()
        for utterance, expected in [
            ("could you please tell me how to boil an egg", "boil an egg"),
            ("can you tell me how to boil an egg", "boil an egg"),
            ("can you explain how to tie a tie", "tie a tie"),
            ("could you please explain how to tie a tie", "tie a tie"),
            ("please show me how to boil an egg", "boil an egg"),
            ("show me how to boil an egg", "boil an egg"),
            ("i want to know how to boil an egg", "boil an egg"),
            ("i need to learn how to tie a tie", "tie a tie"),
        ]:
            self.assertEqual(skill.extract_keyword(utterance, "en-US"), expected,
                             f"failed to extract query from: {utterance!r}")


class TestHandleIntent(unittest.TestCase):
    def test_missing_result_speaks_failure(self):
        skill = _make_skill()
        skill.speak_dialog = MagicMock()
        skill.get_how_to = MagicMock(return_value=None)
        skill.handle_how_to_intent(Message("t", {"query": "tie a tie"}))
        skill.speak_dialog.assert_called_with("howto_failure")


class TestGuiForEverySession(unittest.TestCase):
    def _speaking_skill(self):
        skill = _make_skill()
        skill.gui = MagicMock()
        skill.speak_dialog = MagicMock()
        skill.speak = MagicMock()
        skill.set_context = MagicMock()
        return skill

    def _how_to(self):
        return {"title": "Boil an egg",
                "steps": [{"summary": "Boil.", "description": "Wait.",
                           "picture": "http://example.com/a.jpg"}]}

    def test_speak_how_to_shows_image_for_non_default_session(self):
        from ovos_bus_client.session import Session
        skill = self._speaking_skill()
        sess = Session("satellite")
        skill.session_results[sess.session_id] = {}
        skill.speak_how_to(self._how_to(), sess)
        skill.gui.show_image.assert_called_once_with(
            caption="Boil an egg", url="http://example.com/a.jpg",
            override_idle=True, override_animations=True)
        skill.gui.release.assert_called_once_with()

    def test_stop_session_releases_gui_for_non_default_session(self):
        from ovos_bus_client.session import Session
        skill = self._speaking_skill()
        sess = Session("satellite")
        skill.session_results[sess.session_id] = {"selected": True}
        self.assertTrue(skill.stop_session(sess))
        skill.gui.release.assert_called_once_with()


class TestGuiWireSessions(unittest.TestCase):
    """The GUI frames a how-to puts on the bus, and the session of each one.

    ovos-gui picks the screen from ``context.session.session_id``, and reads a
    frame with no session as "default", the local device.
    """
    CLOSING = ("mycroft.gui.screen.close", "gui.clear.namespace")

    def setUp(self):
        self.skill = _make_skill()
        self.skill.speak = MagicMock()
        self.skill.speak_dialog = MagicMock()
        self.frames = []
        self.skill.bus.on("message", self._record)

    def _record(self, frame):
        frame = json.loads(frame)
        session = frame["context"].get("session") or {}
        self.frames.append((frame["type"], session.get("session_id", "default"),
                            frame["data"]))

    def _sessions(self, *types):
        return [(t, sid) for t, sid, _ in self.frames if t in types]

    def _emit(self, msg_type, session_id, data=None):
        self.skill.bus.emit(Message(
            msg_type, data or {}, {"session": Session(session_id).serialize()}))

    def _read_how_to(self, session_id):
        self.skill.session_results[session_id] = {"how_to": {
            "title": "Boil an egg",
            "steps": [{"summary": "Boil.", "description": "Wait.",
                       "picture": "http://example.com/a.jpg"}]}}
        self._emit("question:action.test.wikihow", session_id,
                   {"phrase": "how to boil an egg", "answer": "intro",
                    "skill_id": "test.wikihow"})
        self.assertNotIn(session_id, self.skill.session_results)

    def test_page_goes_to_the_satellite(self):
        self._read_how_to("satellite")
        shown = [(sid, data["page_names"]) for t, sid, data in self.frames
                 if t == "gui.page.show"]
        self.assertEqual(shown, [("satellite", ["SYSTEM_ImageFrame"])])

    @pytest.mark.xfail(strict=True, reason="OpenVoiceOS/ovos-skill-wikihow#143: "
                       "satellite release closes the default session's page")
    def test_satellite_end_leaves_the_local_screen(self):
        self._read_how_to("satellite")
        self.assertEqual(self._sessions(*self.CLOSING),
                         [("gui.clear.namespace", "satellite")])

    @pytest.mark.xfail(strict=True, reason="OpenVoiceOS/ovos-skill-wikihow#143: "
                       "satellite release closes the default session's page")
    def test_satellite_stop_leaves_the_local_screen(self):
        self.skill.session_results["default"] = {"selected": True}
        self.skill.session_results["satellite"] = {"selected": True}
        self._emit("test.wikihow.stop", "satellite")
        self.assertTrue(self.skill.session_results["satellite"]["stop_signaled"])
        self.assertNotIn("stop_signaled", self.skill.session_results["default"])
        self.assertEqual(self._sessions(*self.CLOSING),
                         [("gui.clear.namespace", "satellite")])

    def test_local_end_and_stop_close_the_local_screen(self):
        closed = [("gui.clear.namespace", "default"),
                  ("mycroft.gui.screen.close", "default")]
        self._read_how_to("default")
        self.assertEqual(self._sessions(*self.CLOSING), closed)

        self.frames.clear()
        self.skill.session_results["default"] = {"selected": True}
        self._emit("test.wikihow.stop", "default")
        self.assertEqual(self._sessions(*self.CLOSING), closed)


if __name__ == "__main__":
    unittest.main()
