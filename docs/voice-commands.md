# Voice commands
<!-- agent-hint
covers: the two paths to the skill, the word lists that block a sentence, the languages
source: __init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: answers.md
-->

This page shows which sentences reach the skill, and in which languages.

A sentence reaches the skill in one of two ways.

```mermaid
flowchart TD
    U["Your sentence"] --> N{"Matches wikihow.intent?"}
    N -- yes --> Q["Search wikiHow for the query"]
    Q --> R["Read the steps"]
    N -- no --> C["Common query pipeline asks the skill"]
    C --> B{"Holds a blocked word?"}
    B -- yes --> X["No answer from this skill"]
    B -- no --> F{"Matches a form of howto.intent?"}
    F -- no --> X
    F -- yes --> S["Search wikiHow with the whole sentence"]
    S --> A["Offer the introduction as the answer"]
    A --> W{"Pipeline selects this answer?"}
    W -- yes --> H["Say the introduction, then read the steps"]
```

## Sentences that name wikiHow

The intent `wikihow.intent` handles these sentences. It searches for the words in the place of `{query}`. Some of the en-US forms are:

- `search wikihow for {query}`
- `look up {query} on wiki how`
- `what does wikihow say about {query}`
- `is there a wikihow article about {query}`

All the forms are in [locale/en-US/wikihow.intent](../locale/en-US/wikihow.intent). Three more files limit this intent:

- `wikihow.required` lists the names that the sentence must hold: "wikihow" or "wiki how".
- `wikihow.blacklist` blocks a sentence that holds "weather", "meteorology" or "wordnet".
- `query.blacklist` tells the intent engine not to accept a pronoun, such as "it" or "that", as the query.

## Sentences that do not name wikiHow

The common query pipeline handles these sentences. Add `ovos-common-query-pipeline-plugin` to `intents.pipeline` in `mycroft.conf`, near the end of the list. The test [test_common_query_howto_surface.py](../test/end2end/test_common_query_howto_surface.py) shows one such list.

The pipeline has its own rules for what a question is. It needs three words or more and a question word of the language. It also rejects some words. See the [plugin source](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin) and its `locale` folder.

The pipeline reads the question words from a `QuestionWord.voc` list there. It can use the list of a close variant, for example es-ES for es-CO. A language with no such list gets no common query answer.

Then the skill applies its own checks.

1. A sentence that holds a blocked word gets no answer. The en-US words are:

| File | Blocked words |
| --- | --- |
| `misc_blacklist.voc` | "can you", "explain", "how long", "install", "is it", "skills", "what time", "you do" |
| `weather.voc` | "meteorology", "weather" |

2. The sentence must match a form of `howto.intent`, such as `how do i {query}`, `how to {query}`, `what are the steps to {query}` or `i want to know how to {query}`. All the forms are in [locale/en-US/howto.intent](../locale/en-US/howto.intent).

The blocked words win over the forms. For example, "how to install linux" and "can you tell me how to boil an egg" get no answer from this skill. See [issue 156](https://github.com/OpenVoiceOS/ovos-skill-wikihow/issues/156).

The skill then searches wikiHow with the whole sentence. The pipeline waits a limited time for the answer. The key `max_response_wait` under `intents.ovos-common-query-pipeline-plugin` in `mycroft.conf` sets this time. The default `mycroft.conf` gives 6 seconds. When several skills answer, the pipeline selects one answer.

## Languages

For common query, the skill reads `howto.intent` for `lang` and for each entry of `secondary_langs` in `mycroft.conf`. The language and region of each tag must match a folder in `locale/`. Thus `en-US` and `en-us` work, and `en` does not. The skill keeps one set of forms for each language. With two variants of one language, such as pt-PT and pt-BR, only one set stays.

The table shows one form of `howto.intent` and one form of `wikihow.intent`. The last column is the wikiHow site that the skill searches.

| Language | Common query form | Form that names wikiHow | wikiHow site |
| --- | --- | --- | --- |
| pt-PT | `como posso {query}` | `como posso {query} usando o wikihow` | pt.wikihow.com |
| pt-BR | `me mostre como {query}` | `o que o wikihow diz sobre {query}` | pt.wikihow.com |
| es-CO | blocked: `cómo` | `qué dice wikihow sobre {query}` | es.wikihow.com |
| fr-FR | `comment faire {query}` | `cherche {query} sur WikiHow` | fr.wikihow.com |
| it-IT | `come faccio a {query}` | `cosa dice wikihow su {query}` | www.wikihow.it |
| de-DE | `wie kann ich {query}` | `was sagt wikihow über {query}` | de.wikihow.com |
| nl-NL | `hoe kan ik {query}` | `wat zegt wikihow over {query}` | nl.wikihow.com |
| da-DK | blocked: `hvordan` | `hvad siger wikihow om {query}` | English, translated |
| kab | `amek zemreɣ ad {query}` | `d acu i d-yenna wikihow ɣef {query}` | English, translated |
| hi-IN | not supported | not supported | |
| bn-IN | not supported | not supported | |
| mwr | not supported | not supported | |
| ca-ES | blocked: `com` | `què diu wikihow sobre {query}` | English, translated |
| en-US | `how do i {query}` | `what does wikihow say about {query}` | www.wikihow.com |
| es-ES | blocked: `cómo` | `qué dice wikihow sobre {query}` | es.wikihow.com |
| eu-ES | `nola egin {query}` | `zer dio wikihow-k honi buruz {query}?` | English, translated |
| fa-IR | `چگونه می توانم {query}` | `جستجو {query} در wikihow` | English, translated |
| gl-ES | `como podo {query}` | `que di wikihow sobre {query}` | English, translated |
| pl-PL | `w jaki sposób {query}` | `wyszukiwanie {query} na wiki-how` | English, translated |
| ru-RU | `Как {query}` | `поиск {query} на wikihow` | ru.wikihow.com |
| sv-SE | `hur kan jag {query}` | `vad säger wikihow om {query}` | English, translated |

Common query has two limits.

- In ca-ES, da-DK, es-CO and es-ES, the blocked words of the skill include the word for "how". A "how" question in these languages gets no common query answer from this skill. See [issue 156](https://github.com/OpenVoiceOS/ovos-skill-wikihow/issues/156).
- The pipeline plugin has no question word list (`QuestionWord.voc`) for fa-IR, kab, pl-PL, ru-RU and sv-SE. The forms of these languages do not work through that pipeline. See [issue 117](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/issues/117).

In these languages, use a sentence that names wikiHow.

[Answers, stop and screen](answers.md) tells what "English, translated" means.

---

[Home](index.md) · [Next →](answers.md)
