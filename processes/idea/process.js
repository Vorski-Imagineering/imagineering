HOLON.data("process", [
{
  "id": "idea",
  "name": "Idea",
  "purpose": "Keep an idea someone raised as a thread people add to, until it becomes something (a decision, a to-do, a document, another flow) or is parked",
  "length": "short",
  "steps": [
    {
      "id": "raise",
      "name": "Raise the idea",
      "who": {
        "kind": "any"
      },
      "gives": "the idea",
      "complete": {
        "when": "any"
      },
      "makes": [
        "document"
      ],
      "skill": "idea"
    },
    {
      "id": "build",
      "name": "Build on it",
      "who": {
        "kind": "any"
      },
      "gives": "a thought",
      "complete": {
        "when": "any"
      },
      "uses": [
        "document"
      ],
      "skill": "idea"
    },
    {
      "id": "decide",
      "name": "Decide what it becomes",
      "who": {
        "kind": "any"
      },
      "gives": "what it became",
      "complete": {
        "when": "any"
      },
      "uses": [
        "document"
      ],
      "makes": [
        "decision",
        "to-do",
        "document"
      ],
      "skill": "idea"
    }
  ],
  "may_trigger": [
    "seed",
    "meeting",
    "questionnaire",
    "workshop",
    "research"
  ]
},
]);
