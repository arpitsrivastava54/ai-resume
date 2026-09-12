Phase 1 — AI Resume & Job Recommendation System Architecture
1. Phase 1 Objective
Phase 1 ka goal hai:
Candidate ke resume ko understand karke ek structured Candidate Profile banana, uski Resume Quality Score calculate karna, aur us profile ke basis par relevant jobs retrieve, match, rank aur explain karna.
Phase 1 ke do major parts:

PHASE 1
│
├── Part 1 — Resume Intelligence
│   ├── Resume Parsing
│   ├── Resume Understanding
│   ├── Candidate Profile
│   ├── Feature Extraction
│   ├── Resume Scoring
│   └── Resume Feedback
│
└── Part 2 — Job Recommendation
    ├── Job Ingestion
    ├── Job Understanding
    ├── Job Profile
    ├── Job Retrieval
    ├── Candidate ↔ Job Matching
    ├── Job Ranking
    └── Recommendation Explanation

2. Complete High-Level Architecture

                             ┌─────────────────────┐
                              │      CANDIDATE      │
                              └──────────┬──────────┘
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │   Resume Upload     │
                              │     PDF / DOCX      │
                              └──────────┬──────────┘
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │   Document Parser   │
                              └──────────┬──────────┘
                                         │
                                         ▼
                                  Raw Resume Text
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │       LLM #1        │
                              │ Structured Extraction│
                              └──────────┬──────────┘
                                         │
                                         ▼
                              Structured Resume JSON
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │    Normalization    │
                              │     DB + Rules      │
                              └──────────┬──────────┘
                                         │
                                         ▼
                              Canonical Candidate Data
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │ Feature Extraction  │
                              │ Code + LLM #2       │
                              └──────────┬──────────┘
                                         │
                          ┌──────────────┴──────────────┐
                          │                             │
                          ▼                             ▼
                 Resume Scoring                 Job Recommendation
                          │                             │
                          ▼                             ▼
                  Scoring Engine                  Job Retrieval
                          │                             │
                          ▼                             ▼
                   Resume Score                    Top Jobs
                                                        │
                                                        ▼
                                                Matching Engine
                                                        │
                                                        ▼
                                                   Match Score
                                                        │
                                                        ▼
                                                     Ranking
                                                        │
                                                        ▼
                                                  Top Jobs
                                                        │
                          ┌─────────────────────────────┘
                          │
                          ▼
                       LLM #3
                          │
                          ▼
               Explanation + Suggestions

3. Part 1 — Resume Intelligence
3.1 Resume Upload
Input:
PDF
DOCX
Storage:
Object Storage
      ↓
Resume File
System creates:
resume_id
candidate_id
file_location
file_type
upload_timestamp

4. Resume Parsing
Parser ka responsibility sirf document ko readable text mein convert karna hai.
Resume PDF/DOCX
      ↓
Document Parser
      ↓
Raw Text
Example:

Rahul Sharma
Backend Developer
3.5 years experience...
Skills:
NodeJS
Express JS
Mongo DB
...
Parser:
sections identify kar sakta hai
text extract karega
page/order preserve karega
optionally tables/layout information preserve karega
But parser candidate ko score nahi karega.

5. LLM #1 — Structured Resume Extraction
Raw text:
     ↓
    LLM #1
      ↓
Structured Resume JSON
Example:

{
  "candidate": {
    "name": "Rahul Sharma"
  },
  "experience": [
    {
      "title": "Backend Developer",
      "duration_months": 42
    }
  ],
  "skills": [
    "NodeJS",
    "Express JS",
    "Mongo DB",
    "Docker"
  ],
  "education": [
    {
      "degree": "B.Tech",
      "field": "Computer Science"
    }
  ],
  "projects": [
    {
      "name": "E-commerce API",
      "technologies": [
        "NodeJS",
        "Express JS"
      ]
    }
  ]
}
LLM #1 ka role
Understand and structure.
Not:
❌ Final score
❌ Job match
❌ Recommendation

6. Normalization Layer
Structured data ko canonical representation mein convert karenge.
Example:

NodeJS / Node.js / Node JS  ──►  Node.js
ReactJS / React.js / React JS ──►  React
Normalization pipeline:

Extracted Value ──► Text Cleanup ──► Alias Lookup ──► Canonical Entity ──► Canonical ID
Knowledge base:
React.js ──┐
ReactJS  ──┼──→ React
React JS ──┘
Important:
React
React Native
ko same entity nahi banayenge.
Instead:
React
   ↕
RELATED_TO
   ↕
React Native

7. Candidate Profile
Normalization ke baad clean Candidate Profile banega.
Example:

{
  "role": "Backend Developer",
  "experience_years": 3.5,
  "skills": [
    "Node.js",
    "Express.js",
    "MongoDB",
    "Docker"
  ],
  "domains": [
    "E-commerce",
    "Real-time Applications"
  ],
  "projects": [
    {
      "name": "E-commerce API",
      "technologies": [
        "Node.js",
        "Express.js",
        "MongoDB"
      ]
    }
  ],
  "education": {
    "degree": "B.Tech",
    "field": "Computer Science"
  }
}
Ye Phase 1 ka central object hai.
Same Candidate Profile:
             Candidate Profile
                 │        │
        ┌────────┘        └─────────┐
        ▼                            ▼
 Resume Scoring               Job Recommendation

8. Feature Extraction
Candidate Profile se scoring/matching ke liye features generate honge.
Deterministic features
Code calculate kar sakta hai:

experience_years = 3.5
skill_count = 4
project_count = 2
has_metrics = true
metric_count = 1
Semantic features
LLM #2 useful ho sakta hai:

technical_depth = 0.85
impact_strength = 0.80
specificity = 0.90
leadership_signal = 0.30
So:
Candidate Profile
       ↓
Feature Extraction
       │
       ├── Code / Rules
       │
       └── LLM #2
              ↓
         Feature Set
LLM-generated features signals hain, final score nahi.

9. Resume Scoring Engine
Feature Set:
      ↓
Resume Scoring Engine
Example:

Skills          = 88
Experience      = 90
Projects        = 82
Achievements    = 75
Education       = 90
ATS             = 85
Completeness    = 90
Weights:

Skills          25%
Experience      25%
Projects        15%
Achievements    15%
Education        5%
ATS             10%
Completeness     5%
Engine:
Feature Values
      +
Weights
      +
Rules
      +
Thresholds
      ↓
Resume Score
Example:
Resume Score = 86/100
Final score LLM nahi banata.

10. Part 2 — Job Recommendation
Ab same Candidate Profile ko Job Recommendation system consume karega.
Candidate Profile
        ↓
Job Recommendation

11. Job Ingestion
Jobs external sources se aa sakti hain:
Job APIs
Partner feeds
Company career pages
Internal sources
Flow:
Job Source
    ↓
Job Ingestion
    ↓
Raw Job
    ↓
Job Parser
    ↓
LLM / Structured Extraction
    ↓
Job JSON
Example:

{
  "title": "Backend Software Engineer",
  "experience_min": 3,
  "required_skills": [
    "Node.js",
    "PostgreSQL"
  ],
  "preferred_skills": [
    "AWS"
  ],
  "domain": "SaaS",
  "responsibilities": [
    "Build scalable backend APIs",
    "Develop server-side services"
  ]
}

12. Job Normalization
Same normalization system:
NodeJS
Node.js
Node JS
     ↓
Node.js
Skills, roles, domains, education, etc. canonicalize honge.
Result:
Raw Job
   ↓
Normalized Job
   ↓
Canonical Job Profile

13. Job Semantic Representation
Job ka semantic representation create kar sakte hain:
Backend Software Engineer.
Build scalable Node.js backend APIs
and server-side services for SaaS applications.
↓
Embedding Model
       ↓
Job Profile Embedding
Required skills ke liye semantic representation bhi maintain ki ja sakti hai:
Node.js
PostgreSQL
↓
Skills Embedding
V1 mein har field ki embedding banana necessary nahi hai.
Start with meaningful representations.

14. Candidate Semantic Representation
Candidate Profile se:
Backend Developer with 3.5 years of experience.
Experienced in Node.js, Express.js and MongoDB.
Built scalable REST APIs and e-commerce systems.
↓
Embedding Model
       ↓
Candidate Profile Embedding
Potentially:
Candidate Skills Embedding
Candidate Profile Embedding

15. Job Retrieval
Suppose:
1,000,000 jobs
Hum sab jobs ko detailed matching nahi karenge.
First filters:
1,000,000
     ↓
Basic filtering
     ↓
50,000
Then vector retrieval:
Candidate Profile Embedding
            ↓
       Vector Search
            ↓
        Top ~500 jobs
Yahan embedding ka primary role hai:
Semantic relevance ke basis par potentially useful jobs retrieve karna.

16. Candidate ↔ Job Matching
Ab top ~500 jobs ko detailed Matching Engine process karega.
Candidate:
Role: Backend Developer
Experience: 3.5 years

Skills:
Node.js
Express.js
MongoDB
Docker
Job:
Role: Backend Software Engineer
Experience: 3+ years

Required:
Node.js
PostgreSQL

Preferred:
AWS
Matching signals:
Node.js
→ Exact Match ✓

PostgreSQL
→ Missing

AWS
→ Missing preferred skill

Experience
3.5 >= 3
→ Match ✓

Role
Backend Developer
↕
Backend Software Engineer
→ Semantic similarity HIGH

Project
REST API development
↕
Backend API responsibility
→ Semantic similarity HIGH

17. Matching Features
Engine ko:

{
  "required_skill_match": 0.50,
  "preferred_skill_match": 0.00,
  "experience_match": 1.00,
  "role_similarity": 0.93,
  "responsibility_similarity": 0.91,
  "domain_similarity": 0.80
}
mil sakta hai.
Yahan:
Rules
Knowledge Base
Embeddings
sab contribute kar sakte hain.

18. Matching Engine
Matching features:
       ↓

┌─────────────────────────┐
│   Job Matching Engine   │
├─────────────────────────┤
│ Rules                   │
│ Weights                 │
│ Thresholds              │
│ Semantic signals        │
│ Required constraints    │
└────────────┬────────────┘
             ↓
       Match Score
Example:
Job A → 91
Job B → 87
Job C → 83
Job D → 79
Then:
Sort DESC
     ↓
Ranking
     ↓
Top 20

19. Embeddings ka Exact Role
Ye Phase 1 mein especially important distinction hai.
Normalization
ReactJS → React
Question:
Same canonical entity kya hai?
Knowledge Base
Express.js
     ↓
BUILT_ON
     ↓
Node.js
Question:
Relationship kya hai?
Embedding
"Built REST APIs using Express"
              ↕
"Develop scalable Node.js backend APIs"
Question:
Meaning/context kitna similar hai?
Matching Engine
Exact + Relationship + Semantic + Rules
                  ↓
             Final Score
Question:
Is job ko candidate ke liye kitna suitable score dena hai?

20. LLM Architecture
Phase 1 mein LLM ke roles:

                LLM
                  │
       ┌──────────┼──────────┐
       ↓          ↓          ↓
    LLM #1     LLM #2     LLM #3
       │          │          │
       ↓          ↓          ↓
  Extraction   Semantic   Explanation
               Features
LLM #1
Resume → Structured JSON
LLM #2
Resume/Profile → Semantic Features
Potentially Job understanding bhi isi structured/semantic processing pipeline se ho sakti hai.
LLM #3
Score + Evidence → Human-readable explanation

21. Final Recommendation Output
User ko:

┌─────────────────────────────────────┐
│ Backend Software Engineer           │
│                                     │
│ Match Score: 91%                    │
│                                     │
│ ✓ Node.js                           │
│ ✓ 3+ years experience               │
│ ✓ Backend API experience            │
│                                     │
│ ⚠ PostgreSQL not found              │
│ ⚠ AWS not demonstrated              │
│                                     │
│ Why recommended:                    │
│ Your backend experience and Node.js  │
│ expertise strongly align with the   │
│ core responsibilities of this role. │
└─────────────────────────────────────┘

22. Component Responsibility Map

Component
Responsibility
Document Parser
PDF/DOCX → text
LLM #1
Text → structured data
Normalization
Raw values → canonical values
Knowledge Base
Entities + relationships
Feature Extractor
Profile → scoring/matching features
Embedding Service
Semantic representation
Vector Search
Relevant jobs retrieve karna
Resume Scoring Engine
Resume quality score
Job Matching Engine
Candidate-job suitability score
Ranking Engine
Jobs ko order karna
LLM #3
Explanation & suggestions


23. Most Important Architecture Principle
LLM, Embedding aur Scoring Engine teen alag responsibilities hain.
LLM
↓
UNDERSTANDING

Embedding
↓
SEMANTIC SIMILARITY / RETRIEVAL

Scoring Engine
↓
DECISION / SCORE
Aur:
Knowledge Base
↓
STRUCTURED RELATIONSHIPS

24. End-to-End Example
Ek baar complete example:
Resume
"Backend Developer, 3.5 years,
NodeJS, Express JS, Mongo DB..."
             ↓
          Parser
             ↓
          Raw Text
             ↓
          LLM #1
             ↓
      Structured JSON
             ↓
       Normalization
             ↓
Node.js, Express.js, MongoDB
             ↓
      Candidate Profile
             ↓
       Feature Extraction
             ↓
   ┌─────────┴──────────┐
   ↓                    ↓
Resume Features    Recommendation Features
   ↓                    ↓
Resume Scoring      Candidate Embedding
   ↓                    ↓
86/100             Vector Retrieval
                        ↓
                    500 Jobs
                        ↓
               Matching Engine
                        ↓
             Exact + Rules + Semantic
                        ↓
                  Match Scores
                        ↓
                    Ranking
                        ↓
                   Top 20
                        ↓
                    LLM #3
                        ↓
             Explanation + Gaps
Final mental model

                ┌──────────────────┐
                 │      RESUME      │
                 └────────┬─────────┘
                          ↓
                     UNDERSTAND
                          ↓
                  Candidate Profile
                          ↓
              ┌───────────┴───────────┐
              ↓                       ↓
       RESUME QUALITY            JOB RECOMMENDATION
              ↓                       ↓
       Scoring Engine              Retrieval
              ↓                       ↓
       Resume Score               Top Jobs
              ↓                       ↓
                                  Matching Engine
                                      ↓
                                 Match Score
                                      ↓
                                   Ranking
                                      ↓
                                Recommendations
                                      ↓
                               Explanation
Ye Phase 1 ka architectural blueprint hai. Is stage par hume implementation se pehle mainly 5 contracts freeze karne hain: CandidateProfile, JobProfile, FeatureSet, MatchingResult, aur RecommendationResult. Uske baad actual DB schema, APIs, services aur technology choices define karna straightforward ho jayega.

