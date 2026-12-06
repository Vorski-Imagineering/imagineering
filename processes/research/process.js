HOLON.data("process", [
{
  "id": "research",
  "name": "Research",
  "purpose": "Plan a piece of research, get the plan approved, then do it a phase at a time and write it up in formats the team can compare",
  "length": "long",
  "steps": [
    {
      "id": "plan",
      "name": "Plan the research",
      "who": {
        "kind": "any"
      },
      "gives": "the research plan",
      "makes": [
        "plan-document"
      ],
      "skill": "plan-research"
    },
    {
      "id": "approve",
      "name": "Approve the plan",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "approval of the plan",
      "uses": [
        "plan-document"
      ],
      "makes": [
        "decision"
      ],
      "skill": "plan-research"
    },
    {
      "id": "research",
      "name": "Do the research",
      "who": {
        "kind": "any"
      },
      "gives": "a phase of research",
      "uses": [
        "plan-document"
      ],
      "makes": [
        "document"
      ],
      "skill": "do-research"
    },
    {
      "id": "bring-together",
      "name": "Bring it together",
      "who": {
        "kind": "any"
      },
      "gives": "what the research shows",
      "uses": [
        "document"
      ],
      "makes": [
        "summary",
        "to-do"
      ],
      "skill": "do-research"
    }
  ],
  "outline": [
    {
      "id": "phases",
      "heading": "Phases",
      "points": [],
      "step": "research"
    }
  ],
  "may_trigger": [
    "meeting",
    "questionnaire"
  ]
},
]);
