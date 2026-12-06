HOLON.data("process", [
{
  "id": "workshop",
  "name": "Workshop",
  "purpose": "Work through questions together, facilitated live on a page that fills in as people answer",
  "length": "short",
  "steps": [
    {
      "id": "prepare",
      "name": "Prepare the workshop",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the workshop page",
      "uses": [
        "agenda",
        "summary",
        "decision",
        "to-do"
      ],
      "makes": [
        "workshop"
      ],
      "skill": "plan-workshop"
    },
    {
      "id": "hold",
      "name": "Hold the workshop",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "their answers",
      "uses": [
        "workshop"
      ],
      "complete": {
        "when": "any"
      },
      "skill": "run-workshop"
    },
    {
      "id": "write-up",
      "name": "Write it up",
      "who": {
        "kind": "any"
      },
      "gives": "the summary",
      "uses": [
        "workshop"
      ],
      "makes": [
        "summary",
        "decision",
        "to-do"
      ],
      "skill": "write-up-workshop"
    }
  ],
  "may_trigger": [
    "questionnaire",
    "meeting",
    "workshop"
  ]
},
]);
