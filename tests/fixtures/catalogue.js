HOLON.data("catalogue", [
{
  "kind": "process",
  "id": "questionnaire",
  "name": "Questionnaire",
  "purpose": "Ask a set of people the same questions and bring the answers together",
  "length": "short",
  "maturity": "draft",
  "steps": [
    {"id": "draft", "name": "Draft the questions", "who": {"kind": "person", "ref": "starter"},
     "gives": "the questions", "makes": ["questionnaire"], "skill": "draft-questionnaire"},
    {"id": "answer", "name": "Everyone answers", "who": {"kind": "everyone", "ref": "participants"},
     "gives": "answers", "makes": ["response"], "complete": {"when": "all", "or_deadline": true},
     "if_missing": "go on without them and say so in the summary", "skill": "answer-questionnaire"},
    {"id": "bring-together", "name": "Bring the answers together", "who": {"kind": "any"},
     "uses": ["response"], "makes": ["summary"], "skill": "summarise-responses"}
  ],
  "may_trigger": ["meeting"]
},
{
  "kind": "process",
  "id": "plan-a-chapter",
  "name": "Plan a chapter",
  "purpose": "Plan the next chapter against the last",
  "length": "long",
  "maturity": "draft",
  "outline": [{"id": "goals", "heading": "What are we doing?", "points": ["Goals"], "step": "goals"}],
  "steps": [
    {"id": "look-back", "name": "Look back", "who": {"kind": "any"}, "makes": ["review"]},
    {"id": "goals", "name": "What are we doing", "who": {"kind": "everyone", "ref": "participants"},
     "may_trigger": ["questionnaire", "meeting"]}
  ],
  "may_trigger": []
},
]);
