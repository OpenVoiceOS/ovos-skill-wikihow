# Solver and persona
<!-- agent-hint
covers: the entry points, the WikiHowSolver class, the WikiHow persona
source: __init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

The package also holds a question solver and a persona. Use them to get wikiHow answers without the skill.

## Entry points

| Group | Name | Object |
| --- | --- | --- |
| `ovos.plugin.skill` | `ovos-skill-wikihow.openvoiceos` | `ovos_skill_wikihow:WikiHowSkill` |
| `neon.plugin.solver` | `ovos-solver-wikihow-plugin` | `ovos_skill_wikihow:WikiHowSolver` |
| `opm.plugin.persona` | `WikiHow` | `ovos_skill_wikihow:WIKIHOW_PERSONA` |

## Use from Python

```python
from ovos_skill_wikihow import WikiHowSolver

solver = WikiHowSolver({"verbose": False})
print(solver.get_spoken_answer("how to use linux", lang="en"))
```

The call reads wikiHow over the network. `get_spoken_answer` returns one text for the first article:

- the title,
- the introduction,
- one line `number - summary` for each step, and after it the description when `verbose` is `true`.

The config key `verbose` is `true` by default. The method returns `None` when the search gives no article.

Always give `lang`, and use a language that has a wikiHow site. The solver does not translate.

`get_data(query, lang="en")` returns the first article as a dictionary, or `None`.

## Persona

The package gives the persona `WikiHow` to [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona). Its solvers are `ovos-solver-wikihow-plugin` and then `ovos-solver-failure-plugin`. `ovos-persona` installs the second one as its dependency. For the setup of personas, see [Personas](https://openvoiceos.github.io/beta-technical-manual/personas/) in the OVOS technical manual.

---

[← Prev](answers.md) · [Home](index.md)
