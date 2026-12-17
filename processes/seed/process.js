HOLON.data("process", [
{
  "id": "seed",
  "name": "Seed an idea",
  "purpose": "Take an idea from its first sources to a decision, and if the answer is yes, to a finished project of its own",
  "length": "long",
  "steps": [
    {
      "id": "capture",
      "skill": "capture-seed",
      "name": "Capture the idea",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "what the idea started from, and a first brief",
      "makes": [
        "document"
      ]
    },
    {
      "id": "develop",
      "skill": "develop-seed",
      "name": "Develop the concept",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the concept",
      "uses": [
        "document"
      ],
      "makes": [
        "document"
      ]
    },
    {
      "id": "share",
      "skill": "develop-seed",
      "name": "Share the concept",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the concept in a form others can read",
      "uses": [
        "document"
      ],
      "makes": [
        "document"
      ]
    },
    {
      "id": "decide",
      "skill": "develop-seed",
      "name": "Decide: grow, park or drop",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the decision",
      "uses": [
        "document"
      ],
      "makes": [
        "decision"
      ]
    },
    {
      "id": "grow",
      "name": "Grow it into a project",
      "who": {
        "kind": "person",
        "ref": "starter"
      },
      "gives": "the new project",
      "skill": "grow-seed",
      "uses": [
        "document",
        "decision"
      ]
    }
  ],
  "may_trigger": [
    "research",
    "meeting",
    "questionnaire",
    "workshop"
  ]
},
]);
