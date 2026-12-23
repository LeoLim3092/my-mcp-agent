---
name: game-narrative
description: How to write this game's story bible, outline, chapters and branching dialogue, with the dialogue JSON format and its checker. Use when writing, revising or reviewing any story, chapter, quest, character or dialogue for the game.
---

# Writing the game's narrative

## Files

| File | Holds |
| --- | --- |
| `docs/narrative/story-bible.md` | World, rules, cast, voices, tone. The source of truth |
| `docs/narrative/outline.md` | One entry per chapter: goal, turn, choice, what changes |
| `docs/narrative/story.json` | Every speaker id and story flag |
| `docs/narrative/chapters/chNN.md` | One chapter, scene by scene |
| `docs/narrative/dialogue/chNN_sNN_<slug>.json` | One conversation |

Work from the top down. The setting in the story bible comes from LEO. If it is
still blank, ask for it and write nothing that depends on it. Once it is there, a
chapter needs an outline entry and a conversation needs a scene. If one of those
is missing, write a short draft of it first.

Each `.md` file has a `Status: draft` or `Status: approved` line under its title.
Each dialogue file has a `status` field with the same two values.

## Story

Record LEO's setting in the bible in LEO's terms before adding to it. A strong
story has a problem that people disagree about, where each side has a good reason.
The bible needs four things before chapters start. Ask LEO about any that are
missing, all in one message:

- **Premise:** who the player is, what goes wrong, and why they cannot walk away.
- **Central question:** the disagreement the whole game is about.
- **Rules of the world:** what the technology can and cannot do, and what it costs.
- **Cast:** for each person, what they want, what they are hiding or wrong about,
  and how they talk.

Every chapter must change the situation, so that the next one could not have
happened without it. If a chapter could be removed and nothing after it would
break, cut it or give it a consequence.

## Chapters

Use this layout:

```
# Chapter N: Title
Status: draft
Goal: what the player is trying to do
Turn: what they learn or lose that changes the goal
Choice: what the player decides, and the flag that records it

## Scene 1: Name
Place · who is there · dialogue file, if any
What happens, in present tense.
Play: what the player does with the controls

## Needs
What the game does not have yet
```

- Start each scene as late as possible and leave once it has done its job.
- Let the player do the important thing. If a character does it while the player
  watches, rewrite the scene.
- Alternate talking with playing. Two conversations in a row need a reason.
- When asked for prose, such as a chapter to read, an intro or a log entry, put it
  in the scene it belongs to under a `### Prose` heading.

## Dialogue

People speak because they want something from the person in front of them. Before
writing a conversation, know what each speaker wants from it and what is
different when it ends.

- **One idea per line.** The player reads in the middle of an action game.
- **Voice before information.** With the names covered, a reader should still know
  who is talking. Use the voice notes in the bible: sentence length, what they
  notice first, what they avoid saying.
- **No lectures.** Nobody explains what both people already know. Let the player
  ask, or let the place show it.
- **Leave some of it unsaid.** A character who dodges a question is more
  interesting than one who describes their feelings.
- **Choices are actions or attitudes,** and each reads as something a person would
  say. The player must be able to predict the intent, if not the result.
- **Every choice gets an answer.** If two choices lead to the same place, their
  first replies still differ. Never offer a choice that is ignored.
- **Class moments are extras.** A Warrior, Mage or Ranger choice shows what that
  person knows. It never hides required information from the other classes.

### The player character

The player picks a name, male or female, and one of three classes. So:

- Use `{player_name}` for the name, and only where someone would really say it.
- Address the player as "you". Never use he, she, sir or ma'am for them.
- Do not write the player's private thoughts or past beyond what the bible sets.

### Co-op

Up to 6 players may stand in the same conversation later. Never write that the
player is the only one who came, or that one is special by birth. Story flags
belong to the host's world, so a flag records what the group did.

## Dialogue format

Plain JSON, so that Godot can load it the way it loads the other data files.

```json
{
  "format": 1,
  "id": "ch01_s02_example",
  "chapter": "ch01",
  "status": "draft",
  "start": "ask",
  "nodes": {
    "ask": {
      "speaker": "guide",
      "mood": "tired",
      "text": "The lift is broken. Can you climb?",
      "choices": [
        {"text": "I can climb.", "next": "good", "set": {"ch01_offered_help": true}},
        {"text": "[Ranger] The north side has better holds.", "next": "good", "if": {"class": "ranger"}}
      ]
    },
    "good": {"speaker": "guide", "text": "Then get your boots on.", "end": true}
  }
}
```

**Node fields**

| Field | Meaning |
| --- | --- |
| `speaker` | An id from `story.json`. Required |
| `text` | The line. At most 180 characters. Required |
| `mood` | One word for the portrait or animation. Optional |
| `set` | Flags to change when the line is shown. Optional |
| `branch` | List of `{"if": ..., "next": ...}`. The first match wins, otherwise `next`. Optional |
| `next`, `choices` or `end: true` | Exactly one of these. `branch` needs `next` |

**Choice fields:** `text` (at most 70 characters), `next`, and optional `if` and
`set`. A node has 2 to 4 choices, and at least one of them has no `if`, so nobody
gets stuck.

**Conditions:** `{"class": "warrior"}`, `"mage"` or `"ranger"`, or
`{"flag": "ch01_offered_help", "is": true}`.

**Flags** are true or false and start false. Name them `chNN_what_happened` and
register each in `story.json` with a description and `set_by`: `dialogue` if a
conversation sets it, `game` if something the player does sets it.

**Names:** the file name is the `id` plus `.json`. Do not change an id or a node
name after approval, because saves and translations will refer to them.

## Check

```bash
python3 scripts/check_narrative.py                    # docs/narrative
python3 scripts/check_narrative.py path/to/narrative  # any folder with the same layout
```

It fails on unknown speakers and flags, missing or unreachable nodes,
conversations that cannot end, text that is too long, and choices that could
leave a player with nothing to pick.

## Revision list

Read the work again and fix what fails:

1. Read each branch aloud. Cut any line that sounds written rather than said.
2. Can you delete the first or last line of the conversation? Usually, yes.
3. Does every speaker sound like their voice notes, and unlike each other?
4. Does each choice lead to a reply that heard it?
5. Does anything contradict the bible, the outline or an earlier chapter?
6. Does it work for every class, for male and female, and for a group?
7. Is there a plainer word? Is any image there only to sound impressive?
