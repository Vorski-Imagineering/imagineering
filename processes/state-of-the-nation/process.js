HOLON.data("process", [
{
  "id": "state-of-the-nation",
  "name": "State of the Nation",
  "purpose": "Celebrate the year and tell the world, in one short public report, who we are and where we are heading",
  "length": "short",
  "steps": [
    {
      "id": "invite-and-prepare",
      "name": "Invite and prepare",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the invitation, the questions and the baseline from the year's record",
      "uses": [
        "document",
        "decision",
        "review",
        "summary"
      ],
      "makes": [
        "questionnaire",
        "document"
      ],
      "skill": "state-of-the-nation"
    },
    {
      "id": "reflect",
      "name": "Reflect",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "their answers",
      "uses": [
        "questionnaire",
        "document"
      ],
      "makes": [
        "response"
      ],
      "complete": {
        "when": "all",
        "or_deadline": true
      },
      "if_missing": "the lead decides to go on without them, and the draft says whose view is missing",
      "skill": "answer-questionnaire"
    },
    {
      "id": "draft-report",
      "name": "Draft the report",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "report v1, checked",
      "uses": [
        "response",
        "document"
      ],
      "makes": [
        "document",
        "summary"
      ],
      "skill": "state-of-the-nation"
    },
    {
      "id": "workshop",
      "name": "Editorial workshop",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "their endorsement",
      "uses": [
        "document"
      ],
      "complete": {
        "when": "all"
      },
      "if_missing": "they endorse afterwards with my-part; silence is not agreement",
      "skill": "run-workshop"
    },
    {
      "id": "publish",
      "name": "Publish",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the published report",
      "uses": [
        "document"
      ],
      "makes": [
        "document"
      ],
      "skill": "state-of-the-nation"
    }
  ]
},
]);
