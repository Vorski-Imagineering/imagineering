HOLON.data("process", [
{
  "id": "questionnaire",
  "name": "Questionnaire",
  "purpose": "Ask a set of people the same questions and bring their answers together",
  "length": "short",
  "steps": [
    {
      "id": "draft",
      "name": "Draft the questions",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the questions",
      "makes": [
        "questionnaire"
      ],
      "skill": "draft-questionnaire"
    },
    {
      "id": "answer",
      "name": "Everyone answers",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "answers",
      "makes": [
        "response"
      ],
      "complete": {
        "when": "all",
        "or_deadline": true
      },
      "if_missing": "go on without them and say so in the summary",
      "skill": "answer-questionnaire"
    },
    {
      "id": "bring-together",
      "name": "Bring the answers together",
      "who": {
        "kind": "any"
      },
      "gives": "the summary",
      "uses": [
        "response"
      ],
      "makes": [
        "summary"
      ],
      "skill": "summarise-responses"
    }
  ],
  "may_trigger": [
    "meeting"
  ]
},
]);
