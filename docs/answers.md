# Answers, stop and screen
<!-- agent-hint
covers: the spoken answer, stop, sessions, the screen, translation
source: __init__.py, locale/en-US/step.dialog, locale/en-US/howto_failure.dialog
generated: no
verify: python3 docs/check_examples.py
see: voice-commands.md
-->

This page shows what you hear and see after a question.

## What you hear

The skill says each step with the `step` dialog, for example "Step 1, ..." in en-US. It says the first sentence of the step inside that dialog, and then the other sentences of the step. The [`detailed` setting](../README.md#settings) selects how much text a step has.

The skill removes text in brackets, HTML tags and web addresses from a step before it speaks it. It does not filter the introduction.

The two paths start in different ways:

- After a sentence that names wikiHow, the skill starts with the first step. It does not say the title or the introduction.
- After a common query question, you hear the introduction of the article first, and then the steps.

When wikiHow gives no article, a sentence that names wikiHow gets the `howto_failure` dialog. A common query question gets no answer from this skill.

## Stop

Say "stop" during a guide. The skill speaks no sentence after the one in progress, and it releases the screen. The stop acts on the session that says it.

## Sessions

Each session, such as a HiveMind satellite, has its own guide.

A second question from one session during a guide is a known defect. The two guides share one state, and the first handler can fail. See [issue 146](https://github.com/OpenVoiceOS/ovos-skill-wikihow/issues/146).

## Screen

For each step that has a picture, the skill sends the picture to the screen of the session that asked. The caption is the title of the article. The skill releases the screen at the end of the guide and on stop.

## Languages with no wikiHow site

The skill takes the list of wikiHow sites from the `pywikihow` library. For a language with no site in that list, the skill works as follows:

- It searches the English site with your words. It does not translate your question before the search.
- It translates the title and the steps with the plugin that `language.translation_module` names in `mycroft.conf`.
- It does not translate the introduction. On the common query path, you hear the introduction in English. See [issue 157](https://github.com/OpenVoiceOS/ovos-skill-wikihow/issues/157).

The [language table](voice-commands.md#languages) marks these languages "English, translated".

---

[← Prev](voice-commands.md) · [Home](index.md) · [Next →](solver.md)
