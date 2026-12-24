# WikiHow Skill
<!-- agent-hint
covers: what the skill does, install, the main sentences, the setting, links to the pages
source: __init__.py, pyproject.toml, locale/en-US/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill answers "how to" questions. It reads a guide from [wikiHow](https://www.wikihow.com/) aloud, one step at a time. It also sends the step pictures to the screen.

## Install

```bash
uv pip install --prerelease=allow ovos-skill-wikihow
```

The newest stable release requires `ovos-workshop` below 8.0.0. These pages describe the prereleases.

Run the command in the environment that runs OpenVoiceOS, and then restart OpenVoiceOS. The skill needs an internet connection to read wikiHow.

A question that does not name wikiHow reaches the skill through the common query pipeline. The default `intents.pipeline` list does not hold that pipeline. Install the plugin with `uv pip install --prerelease=allow ovos-common-query-pipeline-plugin`, because its newest stable release also requires `ovos-workshop` below 8.0.0. Then add it to the list in `mycroft.conf`. See [Voice commands](docs/voice-commands.md).

## What to say

| You say | What the skill does | It answers |
| --- | --- | --- |
| "how to boil an egg" | Searches wikiHow with the whole question, through common query | The introduction of the article, then "Step 1, ...", "Step 2, ..." |
| "how do i tie a tie" | The same | The same |
| "what are the steps to change a tire" | The same | The same |
| "search wikihow for tie a tie" | Searches wikiHow for "tie a tie" | "Step 1, ...", "Step 2, ..." |
| "what does wikihow say about setting up a tent" | Searches wikiHow for "setting up a tent" | "Step 1, ...", "Step 2, ..." |
| "stop", during a guide | Stops the guide | |

When a sentence that names wikiHow finds no article, the skill says "i am not sure", "i don't know" or "i tried searching wiki how but couldn't find anything".

Other languages have their own forms, for example `comment faire {query}` (fr-FR), `wie kann ich {query}` (de-DE) and `como posso {query}` (pt-PT). A "how" question does not work through common query in ca-ES, da-DK, es-CO, es-ES, fa-IR, kab, pl-PL, ru-RU and sv-SE. In these languages, use a sentence that names wikiHow. [Voice commands](docs/voice-commands.md#languages) shows each language.

## Settings

| Key | Default | Effect |
| --- | --- | --- |
| `detailed` | `true` | With `true`, the skill reads the summary and the description of each step. With `false`, it reads only the summary. |

Put the key in `~/.config/mycroft/skills/ovos-skill-wikihow.openvoiceos/settings.json`.

## Documentation

| Page | What you get there |
| --- | --- |
| [Voice commands](docs/voice-commands.md) | How a sentence reaches the skill, the words that block it, the languages |
| [Answers, stop and screen](docs/answers.md) | What you hear and see, how to stop, the languages with no wikiHow site |
| [Solver and persona](docs/solver.md) | The question solver and the persona in this package |
| [OVOS technical manual: Fun & Trivia Skills](https://openvoiceos.github.io/beta-technical-manual/skill-examples-fun/) | The skill among the other OVOS skills |

## Related projects

- [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop): the framework of this skill.
- [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core): the assistant that loads this skill.

## Credits

- JarbasAI
- [wikiHow](https://www.wikihow.com/)

## License

[Apache-2.0](LICENSE)
