HOLON.data("process", [
{
  "id": "plan-a-chapter",
  "name": "Plan a chapter",
  "purpose": "Plan the project's next chapter, mapped against what the last one intended and what actually happened",
  "length": "long",
  "steps": [
    {
      "id": "look-back",
      "name": "Look back at the last chapter",
      "who": {
        "kind": "any"
      },
      "gives": "the review",
      "makes": [
        "review"
      ],
      "skill": "look-back"
    },
    {
      "id": "goals",
      "name": "What are we doing",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "a view on goals and success",
      "makes": [
        "decision",
        "summary"
      ],
      "may_trigger": [
        "questionnaire",
        "meeting"
      ],
      "skill": "plan-chapter"
    },
    {
      "id": "people",
      "name": "Who do we need",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "a view on the team",
      "makes": [
        "plan-document"
      ],
      "may_trigger": [
        "meeting"
      ],
      "skill": "plan-chapter"
    },
    {
      "id": "business-model",
      "name": "Business model review",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "a review of the business model",
      "makes": [
        "plan-document",
        "decision"
      ],
      "may_trigger": [
        "meeting"
      ],
      "skill": "plan-chapter"
    },
    {
      "id": "organisation",
      "name": "The organisation we need",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "a part of the plan",
      "makes": [
        "plan-document"
      ],
      "may_trigger": [
        "meeting"
      ],
      "skill": "plan-chapter"
    },
    {
      "id": "agree-plan",
      "name": "Agree the plan",
      "who": {
        "kind": "everyone",
        "ref": "participants"
      },
      "gives": "agreement to the plan",
      "makes": [
        "plan-document",
        "decision"
      ],
      "may_trigger": [
        "meeting"
      ],
      "skill": "plan-chapter"
    }
  ],
  "outline": [
    {
      "id": "goals",
      "heading": "What are we doing?",
      "points": [
        "Goals",
        "Definition of success"
      ],
      "step": "goals"
    },
    {
      "id": "people",
      "heading": "Who do we need?",
      "points": [],
      "step": "people"
    },
    {
      "id": "business-model",
      "heading": "Business model",
      "points": [],
      "step": "business-model"
    },
    {
      "id": "organisation",
      "heading": "The organisation we need",
      "points": [],
      "step": "organisation"
    },
    {
      "id": "plan",
      "heading": "The plan",
      "points": [
        "Decisions",
        "What it sets going"
      ],
      "step": "agree-plan"
    }
  ],
  "may_trigger": [
    "questionnaire",
    "meeting"
  ]
},
]);
