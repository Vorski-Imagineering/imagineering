HOLON.data("catalogue", [
{
  "kind": "process",
  "id": "idea",
  "name": "Idea",
  "purpose": "Keep an idea someone raised as a thread people add to, until it becomes something (a decision, a to-do, a document, another flow) or is parked",
  "length": "short",
  "maturity": "draft",
  "skills": [
    "idea"
  ],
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
{
  "kind": "process",
  "id": "meeting",
  "name": "Meeting",
  "purpose": "Meet with an agenda shaped from where the project stands, and keep what was said, decided and promised",
  "length": "short",
  "maturity": "draft",
  "skills": [
    "log-meeting",
    "plan-agenda",
    "summarise-meeting"
  ],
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
{
  "kind": "process",
  "id": "plan-a-chapter",
  "name": "Plan a chapter",
  "purpose": "Plan the project's next chapter, mapped against what the last one intended and what actually happened",
  "length": "long",
  "maturity": "draft",
  "skills": [
    "look-back",
    "plan-chapter"
  ],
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
{
  "kind": "process",
  "id": "questionnaire",
  "name": "Questionnaire",
  "purpose": "Ask a set of people the same questions and bring their answers together",
  "length": "short",
  "maturity": "draft",
  "skills": [
    "answer-questionnaire",
    "draft-questionnaire",
    "summarise-responses"
  ],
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
{
  "kind": "process",
  "id": "research",
  "name": "Research",
  "purpose": "Plan a piece of research, get the plan approved, then do it a phase at a time and write it up in formats the team can compare",
  "length": "long",
  "maturity": "draft",
  "skills": [
    "do-research",
    "plan-research"
  ],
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
{
  "kind": "process",
  "id": "seed",
  "name": "Seed an idea",
  "purpose": "Take an idea from its first sources to a decision, and if the answer is yes, to a finished project of its own",
  "length": "long",
  "maturity": "draft",
  "skills": [
    "capture-seed",
    "develop-seed",
    "grow-seed"
  ],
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
{
  "kind": "process",
  "id": "state-of-the-nation",
  "name": "State of the Nation",
  "purpose": "Celebrate the year and tell the world, in one short public report, who we are and where we are heading",
  "length": "short",
  "maturity": "draft",
  "skills": [
    "state-of-the-nation"
  ],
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
      "name": "Workshop",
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
      "skill": "plan-workshop"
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
{
  "kind": "process",
  "id": "workshop",
  "name": "Workshop",
  "purpose": "Work through questions together, facilitated live on a page that fills in as people answer",
  "length": "short",
  "maturity": "draft",
  "skills": [
    "plan-workshop",
    "review-workshop",
    "run-workshop",
    "write-up-workshop"
  ],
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
{
  "kind": "type",
  "id": "agenda",
  "name": "Agenda",
  "purpose": "What a meeting will cover and leave with",
  "maturity": "draft",
  "made_by": [
    "meeting"
  ]
},
{
  "kind": "type",
  "id": "decision",
  "name": "Decision",
  "purpose": "Something the team has settled",
  "maturity": "draft",
  "made_by": [
    "meeting",
    "plan-a-chapter",
    "workshop"
  ]
},
{
  "kind": "type",
  "id": "document",
  "name": "Document",
  "purpose": "A file people write and read, with what it is for",
  "maturity": "draft",
  "made_by": [],
  "document": true
},
{
  "kind": "type",
  "id": "meeting-notes",
  "name": "Meeting notes",
  "purpose": "What was said at a meeting",
  "maturity": "draft",
  "made_by": [
    "meeting"
  ]
},
{
  "kind": "type",
  "id": "person",
  "name": "Person",
  "purpose": "A team member or key stakeholder",
  "maturity": "draft",
  "made_by": [
    "start-project"
  ]
},
{
  "kind": "type",
  "id": "plan-document",
  "name": "Plan document",
  "purpose": "A plan, or one part of one",
  "maturity": "draft",
  "made_by": [
    "plan-a-chapter"
  ],
  "document": true
},
{
  "kind": "type",
  "id": "questionnaire",
  "name": "Questionnaire",
  "purpose": "A set of questions put to several people",
  "maturity": "draft",
  "made_by": [
    "questionnaire"
  ]
},
{
  "kind": "type",
  "id": "response",
  "name": "Response",
  "purpose": "One person's answers to a questionnaire",
  "maturity": "draft",
  "made_by": [
    "questionnaire"
  ]
},
{
  "kind": "type",
  "id": "review",
  "name": "Review",
  "purpose": "A look back at a period, organised under the headings of what comes next",
  "maturity": "draft",
  "made_by": [
    "plan-a-chapter"
  ]
},
{
  "kind": "type",
  "id": "summary",
  "name": "Summary",
  "purpose": "What several contributions say, brought together",
  "maturity": "draft",
  "made_by": [
    "questionnaire",
    "meeting",
    "workshop"
  ]
},
{
  "kind": "type",
  "id": "to-do",
  "name": "To-do",
  "purpose": "A piece of work someone has taken on",
  "maturity": "draft",
  "made_by": [
    "meeting",
    "workshop"
  ]
},
{
  "kind": "type",
  "id": "workshop",
  "name": "Workshop",
  "purpose": "The page a workshop is run on, filled with what people answered",
  "maturity": "draft",
  "made_by": [
    "workshop"
  ]
},
{
  "kind": "skill",
  "id": "check-in",
  "name": "check-in",
  "purpose": "Record a short check-in (what I did, what's next, what I need) at the end of a working session."
},
{
  "kind": "skill",
  "id": "create-theme",
  "name": "create-theme",
  "purpose": "Give the project's pages their own look, written as one viewer theme, taken from a website or brand guide."
},
{
  "kind": "skill",
  "id": "create-voice",
  "name": "create-voice",
  "purpose": "Build the project's voice (who we are, who we serve, our story this year, how we sound, the words we use and avoid, a checklist) from its website, published writing and vision documents, and record it on the person's yes, so every assistant writing for the project sounds the same."
},
{
  "kind": "skill",
  "id": "customer-persona",
  "name": "customer-persona",
  "purpose": "Build customer and user personas for a product or venture idea: fast proto-personas from team assumptions, research-backed personas from interviews or data, and JTBD-anchored personas, always labelling what is assumed versus evidenced and planning how to validate it. Use this whenever someone asks who the customer or user is, wants personas, user profiles, target audience, ideal customer profile (ICP), buyer vs user analysis or segmentation for an idea, or shares interview notes and wants them turned into personas."
},
{
  "kind": "skill",
  "id": "doc-page",
  "name": "doc-page",
  "purpose": "Make or change a presentation page (a concept, a proposal, a brief, an info page, a pamphlet) as one styled HTML file, with diagrams, maps of the place and photos, that opens by double-click with no server."
},
{
  "kind": "skill",
  "id": "draw-page",
  "name": "draw-page",
  "purpose": "Make a new page for the project from its data (a team page, a timeline of a flow, a board of to-dos), opening by double-click like the standard pages."
},
{
  "kind": "skill",
  "id": "estimate-outreach",
  "name": "estimate-outreach",
  "purpose": "Turn an agreed outreach or marketing-test plan (segments or personas, channels, volumes, who sends, who has how many hours) into a dated workload estimate - hours per person week by week and day by day, a calendar with the decision date, expected results, costs, and checks against LinkedIn's limits, people's availability and the law on cold email and calls."
},
{
  "kind": "skill",
  "id": "export-chatgpt-as-markdown",
  "name": "export-chatgpt-as-markdown",
  "purpose": "Save a whole ChatGPT conversation, open in Chrome, as a Markdown (.md) file in Downloads, read straight from the page."
},
{
  "kind": "skill",
  "id": "find",
  "name": "find",
  "purpose": "Find flows, documents and people in the project by type, state, person, words or recent change."
},
{
  "kind": "skill",
  "id": "handover",
  "name": "handover",
  "purpose": "Save the state of a working thread (an assistant session) in the project's repository so another person or session can pick it up without the transcript, sorted as a note or a mission (a flow on a journey), for one session or, from a coordinating session, for all of the day's sessions."
},
{
  "kind": "skill",
  "id": "idea-lens-review",
  "name": "idea-lens-review",
  "purpose": "Put a product, venture or service idea through a set of proven lenses (customer persona, jobs-to-be-done, user/customer journey, lean validation and assumption mapping, go-to-market) and come out with the riskiest assumption and the next cheapest experiment. Use this whenever someone shares a raw idea, a pitch, a concept doc, a voice-note transcript or a \"what if we built...\" and wants it pressure-tested, developed, critiqued, de-risked or turned into a plan, even if they never name a framework. Also use it to decide which single lens (persona, JTBD, journey, lean validation, GTM) an idea needs next."
},
{
  "kind": "skill",
  "id": "invite-member",
  "name": "invite-member",
  "purpose": "Bring a new member into the project - record them with their GitHub username, invite them to the project's GitHub repository on the sender's yes, and draft their welcome email from the project's own state with the standard start and follow-up prompts."
},
{
  "kind": "skill",
  "id": "join-project",
  "name": "join-project",
  "purpose": "Get a person into an Imagineering project they were invited to, with one tested path and no improvising - set up the computer in one batch (Git, Python 3, GitHub sign-in; no Homebrew, one app restart at most), sign in to GitHub in the browser, accept the invitation, clone the project into a fixed folder, and say exactly which folder to open next."
},
{
  "kind": "skill",
  "id": "my-part",
  "name": "my-part",
  "purpose": "Show what is waiting on the person at the keyboard and walk them through giving their part."
},
{
  "kind": "skill",
  "id": "new-repo",
  "name": "new-repo",
  "purpose": "Make a brand-new GitHub repository that is an Imagineering project from its first commit, cloned onto this computer and set up so anyone who clones it is offered the plugin."
},
{
  "kind": "skill",
  "id": "next-step",
  "name": "next-step",
  "purpose": "Look across the whole project and propose the two or three most useful things to do next."
},
{
  "kind": "skill",
  "id": "overview",
  "name": "overview",
  "purpose": "Fill in or change the project's Overview (its vision, values, goals, customers and how it communicates; people come from the project's records), drafted from the project's own documents and voice, shown to the person, and saved only on their yes as one ordinary document the dashboard's Overview page shows."
},
{
  "kind": "skill",
  "id": "publish-dashboard",
  "name": "publish-dashboard",
  "purpose": "Put the project's dashboard online for its team, on Cloudflare Pages behind one shared password, rebuilt on every push to main. The one deliberate, opt-in way to host the dashboard."
},
{
  "kind": "skill",
  "id": "remind",
  "name": "remind",
  "purpose": "Draft (and, if the sender's settings allow, send) short reminders to the people who still owe their part in a flow."
},
{
  "kind": "skill",
  "id": "review-sales-material",
  "name": "review-sales-material",
  "purpose": "Review a website, landing page, pitch deck, one-pager, brochure, sales email, social post or programme/workshop offer for its ability to sell, and write a scored review report with quoted evidence and ranked fixes."
},
{
  "kind": "skill",
  "id": "run-status",
  "name": "run-status",
  "purpose": "Say where a flow stands: its lead, its steps, who has and hasn't given their part, what's overdue, its documents and the flows it set off."
},
{
  "kind": "skill",
  "id": "settings",
  "name": "settings",
  "purpose": "Show, change or set up the person's own settings and the contact details kept on their computer."
},
{
  "kind": "skill",
  "id": "show-dashboard",
  "name": "show-dashboard",
  "purpose": "Show the project's dashboard so the person actually sees it, inside the assistant's app when it has a browser pane and in their own web browser, straight from disk with no server."
},
{
  "kind": "skill",
  "id": "start-project",
  "name": "start-project",
  "purpose": "Set up a Git repository as an Imagineering project, or bring an existing project up to date with the plugin."
},
{
  "kind": "skill",
  "id": "start-run",
  "name": "start-run",
  "purpose": "Start a flow on a journey (a questionnaire, a meeting, a workshop, planning a chapter) when a person asks for one."
},
{
  "kind": "skill",
  "id": "sub-projects",
  "name": "sub-projects",
  "purpose": "The repositories a project is made of: which are checked out on this computer and which are not, adding or removing one, and checking out the missing ones."
},
{
  "kind": "skill",
  "id": "transcribe",
  "name": "transcribe",
  "purpose": "Turn a recording (a meeting, a call, an interview, a voice message) into a transcript split by speaker, with names the person confirms, written once beside the recording and reused while the recording is unchanged. Works in any repository or folder. Transcribes on this computer unless the person chooses a service, and uploads only after they say yes."
},
{
  "kind": "skill",
  "id": "work-with-personas",
  "name": "work-with-personas",
  "purpose": "Use personas to plan and carry out marketing - outreach, communications and advertising - and to test them: mark how sure each line is, test personas in small equal batches with a keep-or-drop rule set in advance, plan each channel from the persona, and give AI agents prompts that keep the confidence marks and never invent clients, quotes or numbers."
},
{
  "kind": "skill",
  "id": "wrap-up",
  "name": "wrap-up",
  "purpose": "Close a working session in an Imagineering project so nothing is lost: find what was said or made but not recorded, keep what was learned, commit and push, then check in, and say whether it is safe to close."
},
{
  "kind": "skill",
  "id": "idea",
  "name": "idea",
  "purpose": "Open an idea thread in the project (an \"idea\" flow), add a thought to one, list the open ones, or decide what one becomes (a decision, a to-do, a document, another flow, or parked). Made for use in meetings.",
  "process": "idea"
},
{
  "kind": "skill",
  "id": "log-meeting",
  "name": "log-meeting",
  "purpose": "Log a meeting from its transcript or notes: a short account, the day it was held, who came, the decisions (agreed or proposed, with where they came from and what they replace), the to-dos and the ideas raised, each confirmed with the person before it is recorded. Works for a meeting in a flow and for a past meeting with no flow, one or a whole folder of transcripts.",
  "process": "meeting"
},
{
  "kind": "skill",
  "id": "plan-agenda",
  "name": "plan-agenda",
  "purpose": "Shape a meeting's agenda from where the whole project stands (flows waiting on people, recent answers and decisions, open to-dos and questions), then record it.",
  "process": "meeting"
},
{
  "kind": "skill",
  "id": "summarise-meeting",
  "name": "summarise-meeting",
  "purpose": "Sum up a meeting from its transcript, in the summary that fits the kind of meeting it was (an exploration, a planning meeting, a round of updates, an interview, or a long meeting over many topics), with every point labelled decided, proposed, idea, view, report or question and whose it is. Two independent readings of the whole transcript, merged and checked, never from a recording service's summary, kept beside the transcript with its page and naming the prompt it followed.",
  "process": "meeting"
},
{
  "kind": "skill",
  "id": "look-back",
  "name": "look-back",
  "purpose": "Build the review of the last chapter for a \"plan a chapter\" flow, organised under the new chapter's outline: what was intended, what happened, what carries forward, each point cited to a source actually opened and labelled with how we know it.",
  "process": "plan-a-chapter"
},
{
  "kind": "skill",
  "id": "plan-chapter",
  "name": "plan-chapter",
  "purpose": "Steer a \"plan a chapter\" flow over its weeks: where it stands, which step to open next, which shorter flows each step could set off (offered, never started), and keeping its outline and plan up to date.",
  "process": "plan-a-chapter"
},
{
  "kind": "skill",
  "id": "answer-questionnaire",
  "name": "answer-questionnaire",
  "purpose": "Walk one person through answering a questionnaire, one question at a time, in their own words, and record their answers; in interviewer mode, with short follow-ups and a read-back summary they approve.",
  "process": "questionnaire"
},
{
  "kind": "skill",
  "id": "draft-questionnaire",
  "name": "draft-questionnaire",
  "purpose": "Draft the questions for a questionnaire with the person who started it, and record them so the members find them waiting.",
  "process": "questionnaire"
},
{
  "kind": "skill",
  "id": "summarise-responses",
  "name": "summarise-responses",
  "purpose": "Bring a questionnaire's answers together into a summary: what most people said, where they differ, what nobody mentioned, with credited quotes, naming anyone who didn't answer.",
  "process": "questionnaire"
},
{
  "kind": "skill",
  "id": "do-research",
  "name": "do-research",
  "purpose": "Carry out an approved research plan one phase at a time, possibly over several days: search, write case studies, organisation profiles or briefings in their templates, mark every claim, update the index and links, push to main, and record what is next; then bring it together.",
  "process": "research"
},
{
  "kind": "skill",
  "id": "plan-research",
  "name": "plan-research",
  "purpose": "Plan a piece of research before any searching and get the plan approved: the questions and who they are for, keywords in each language, sources, prompts for deeper searches, the output formats (case studies, organisation profiles, a briefing) and the phases.",
  "process": "research"
},
{
  "kind": "skill",
  "id": "capture-seed",
  "name": "capture-seed",
  "purpose": "Start a seed journey for a new idea and capture what it started from: make its folder, bring in the sources (an exported ChatGPT thread, pasted text, files, links), write the first seed brief, and record each as a document. Asks nothing beyond the idea.",
  "process": "seed"
},
{
  "kind": "skill",
  "id": "develop-seed",
  "name": "develop-seed",
  "purpose": "Carry a seed forward from its brief to a decision: rounds of writing the concept, deeper work as its own flow (research, a meeting, a questionnaire, a workshop), sharing the concept when asked, and the decision to grow, park or drop, including bringing a parked seed back.",
  "process": "seed"
},
{
  "kind": "skill",
  "id": "grow-seed",
  "name": "grow-seed",
  "purpose": "Grow a seed into a finished project with one yes - the GitHub repository, its clone, the project, the person as a member, the parent's look (or one made from a website), the seed's documents carried in, and its place in the parent's list of sub-projects - then commit and push both and show the new dashboard. Asks only for what the seed does not already say.",
  "process": "seed"
},
{
  "kind": "skill",
  "id": "state-of-the-nation",
  "name": "state-of-the-nation",
  "purpose": "Steer a State of the Nation flow, the team's celebration of the year that ends in a short public report, and do its lead's steps - draft the invitation and the factual baseline, write report v1 from everyone's answers, and publish the endorsed report as a page and a two-page PDF.",
  "process": "state-of-the-nation"
},
{
  "kind": "skill",
  "id": "plan-workshop",
  "name": "plan-workshop",
  "purpose": "The way into every workshop - read the journey's workshop kind and its worked example, walk the lead through framing, readiness, questions, page, walkthrough and approval, and have the page approved the evening before; on the day, or for an endorsement afterwards, hand on to the skill that holds it.",
  "process": "workshop"
},
{
  "kind": "skill",
  "id": "review-workshop",
  "name": "review-workshop",
  "purpose": "Review how a workshop ran, after it is held - the time on each slide against its plan, who spoke and how much, what the readback led with and whether it was key, which documents fell behind the room, what worked and what to change - and turn each lesson into a change to the plugin or the next design, on the person's yes.",
  "process": "workshop"
},
{
  "kind": "skill",
  "id": "run-workshop",
  "name": "run-workshop",
  "purpose": "Hold a workshop live in Claude on its approved page - the host shares the page and records each slide's talk, and the assistant writes what each person said onto the slide, then what the room agrees and where it differs, reads it back for a yes and collects what is still open; review a written document on screen in rounds until everyone endorses it, where the agenda says so. Reached through plan-workshop, which every workshop starts from. Use on the day of any workshop (the Workshop journey's \"Hold the workshop\", the State of the Nation workshop), or when someone says \"start the workshop\", \"ask us each question and capture our answers\", \"start at slide 1\", \"endorse the report\".",
  "process": "workshop"
},
{
  "kind": "skill",
  "id": "write-up-workshop",
  "name": "write-up-workshop",
  "purpose": "Write up a workshop from its filled page: a summary with the open questions, and the decisions and to-dos, each confirmed with its people before it is recorded.",
  "process": "workshop"
},
]);
