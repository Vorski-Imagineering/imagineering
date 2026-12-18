HOLON.data("process", [
{
  "id": "meeting",
  "name": "Meeting",
  "purpose": "Meet with an agenda shaped from where the project stands, and keep what was said, decided and promised",
  "length": "short",
  "steps": [
    {
      "id": "plan-agenda",
      "name": "Plan the agenda",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the agenda",
      "uses": [
        "summary",
        "decision",
        "to-do"
      ],
      "makes": [
        "agenda"
      ],
      "skill": "plan-agenda"
    },
    {
      "id": "hold",
      "name": "Hold the meeting",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "attendance",
      "complete": {
        "when": "any"
      }
    },
    {
      "id": "log",
      "name": "Log the meeting",
      "who": {
        "kind": "any"
      },
      "gives": "the notes",
      "uses": [
        "agenda"
      ],
      "makes": [
        "meeting-notes",
        "summary",
        "decision",
        "to-do"
      ],
      "skill": "log-meeting"
    }
  ],
  "may_trigger": [
    "questionnaire",
    "meeting",
    "idea"
  ]
},
]);
