"""
Unit tests for WikiHowSkill.

Uses FakeBus and a stubbed WikiHow backend -- no network, no OVOS daemon.
"""
import unittest
from unittest.mock import MagicMock

from ovos_bus_client.message import Message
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


if __name__ == "__main__":
    unittest.main()
