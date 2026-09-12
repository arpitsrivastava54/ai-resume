Phase 1 — AI Resume & Job Recommendation System
Implementation Specification v1
Candidate-side system | Implementation baseline
1. Purpose
This document converts the Phase 1 architecture discussions into an implementation-ready specification. It defines responsibilities, data contracts, processing flow, scoring boundaries, semantic matching strategy, and implementation sequence for the candidate-side product.
Accept a candidate resume in PDF or DOCX form.
Parse and structure the resume into a Candidate Profile.
Normalize extracted entities such as skills and role names.
Generate features required for resume scoring and job matching.
Produce a deterministic Resume Quality Score.
Ingest and structure jobs into Job Profiles.
Retrieve relevant jobs efficiently from a large job corpus.
Match candidates to jobs using rules, canonical relationships, and semantic signals.
Produce a deterministic Job Match Score and ranking.
Generate explanations and suggestions without allowing the LLM to own the final score.
V1 excludes recruiter/company bulk screening, ATS hiring workflows, and application tracking.
2. Core Architectural Principles
2.1 LLM is not the final score owner
LLMs are used for extraction, semantic understanding, and explanation. Final Resume Scores and Job Match Scores are calculated by product-owned scoring engines.
2.2 Raw/source content is preserved
The public Candidate Profile and Job Profile use normal field names such as description and professional_summary. Do not use _raw suffixes in the public profile contract.
2.3 Canonicalization is different from semantic similarity
Normalization converts aliases/variants into canonical entities.
Knowledge Base stores explicit relationships between entities.
Embedding provides a semantic similarity signal.
LLM handles ambiguous interpretation and language generation.
ReactJS / React.js / React JS -> React                 (normalization)
Express.js -> BUILT_ON -> Node.js                    (knowledge relationship)
"Built REST APIs using Express" <-> "Node.js API work" (semantic similarity)
2.4 Embeddings are signals, not decisions
High vector similarity does not automatically mean a requirement is satisfied. The Matching Engine decides how semantic similarity is interpreted alongside exact matches, required/preferred distinctions, experience, location, and other constraints.
2.5 Candidate Profile is the shared backbone
Candidate Profile
  ├── Resume Scoring
  └── Job Recommendation
3. Phase 1 End-to-End Architecture
CANDIDATE
  |
  v
Resume Upload (PDF/DOCX)
  |
  v
Document Parser Service
  |
  v
Raw Resume Text
  |
  v
LLM #1 — Structured Resume Extraction
  |
  v
Structured Resume JSON
  |
  v
Normalization Service + Knowledge Base
  |
  v
Canonical Candidate Data
  |
  v
Feature Extraction Layer
  |----------------------------|
  v                            v
Deterministic Features      Semantic Features
  |                            |
  |                            v
  |                         LLM #2
  |____________________________|
               v
      Candidate Features
         |             |
         v             v
Resume Scoring      Job Recommendation
     Engine                |
         |                 v
         v            Job Retrieval
   Resume Score            |
                           v
                   Top candidate jobs
                           |
                           v
                    Matching Engine
                           |
                           v
                    Job Match Score
                           |
                           v
                        Ranking
                           |
                           v
                       Top N Jobs
                           |
                           v
                         LLM #3
                  Explanation/Suggestions
4. Part 1 — Resume Intelligence
4.1 Resume Upload
Validate PDF/DOCX, store the original file, create a resume record linked to candidate_id, and initiate processing.
4.2 Document Parser Service
Extract machine-readable text and optional section/layout information. It must not score the resume, determine job match, or invent candidate data.
4.3 LLM #1 — Structured Resume Extraction
Input: parsed resume text. Output: structured resume JSON conforming to the Candidate Profile input schema. Preserve source facts, avoid fabrication, and use null/empty values for missing data according to schema rules.
4.4 Normalization Service
Normalize aliases, clean text, map to canonical entities, deduplicate, and optionally fuzzy-match typos. Keep genuinely different concepts distinct and represent their relationships in the Knowledge Base.
NodeJS  -> Node.js
Node JS -> Node.js
ReactJS -> React
React JS -> React
React Native != React
Express.js != Node.js
5. Candidate Profile Contract
The Candidate Profile is the canonical, normalized candidate representation consumed by downstream systems.
{
 "candidate_id": "cand_123",
 "identity": {
   "name": "Rahul Sharma",
   "email": "rahul@example.com",
   "phone": "+91...",
   "location": {
     "city": "Bangalore",
     "state": "Karnataka",
     "country": "India"
   },
   "social_links": {
     "linkedin": "https://linkedin.com/in/rahul",
     "github": "https://github.com/rahul",
     "portfolio": "https://rahul.dev"
   }
 },
 "professional_summary": "Backend developer with 3.5 years of experience...",
 "experience": [
   {
     "company": "ABC Technologies",
     "title": "Backend Developer",
     "location": {
       "city": "Bangalore",
       "state": "Karnataka",
       "country": "India"
     },
     "start_date": "2022-01",
     "end_date": "2025-06",
     "current": false,
     "description": "Built REST APIs using NodeJS, Express JS and Mongo DB..."
   }
 ],
 "skills": ["Node.js", "Express.js", "MongoDB", "Docker", "Redis"],
 "projects": [
   {
     "name": "E-commerce API",
     "description": "Built scalable REST APIs using NodeJS, Express JS and Mongo DB.",
     "technologies": ["Node.js", "Express.js", "MongoDB"]
   }
 ],
 "education": [
   {
     "institution": "ABC University",
     "degree": "B.Tech",
     "field_of_study": "Computer Science",
     "location": {
       "city": "Bangalore",
       "state": "Karnataka",
       "country": "India"
     },
     "start_date": "2018-08",
     "end_date": "2022-06",
     "description": "Bachelor of Technology in Computer Science and Engineering..."
   }
 ],
 "achievements": [
   {
     "title": "Performance Improvement",
     "description": "Improved API performance by 35% through query optimization."
   }
 ],
 "certifications": [
   {
     "name": "AWS Certified Developer",
     "issuer": "Amazon Web Services",
     "issue_date": "2024-05",
     "expiry_date": null,
     "credential_id": "ABC123",
     "credential_url": "https://example.com/cert/ABC123",
     "description": "AWS Certified Developer – Associate"
   }
 ],
 "preferences": {
   "preferred_roles": ["Backend Developer", "Backend Software Engineer"],
   "preferred_locations": [{"city": "Bangalore", "state": "Karnataka", "country": "India"}],
   "remote_preference": "hybrid",
   "employment_types": ["full_time"],
   "salary_expectation": {
     "min": 1500000,
     "max": 2000000,
     "currency": "INR",
     "period": "year"
   },
   "preferred_domains": ["SaaS", "E-commerce"]
 }
}
Design rules: candidate_id is system-generated; skills is the consolidated canonical skill list; descriptions preserve source wording; scoring/embedding/matching results do not belong in this profile.
6. Feature Extraction Contract
6.1 Deterministic features
{
 "experience_years": 3.5,
 "skill_count": 5,
 "project_count": 2,
 "certification_count": 1,
 "achievement_count": 1,
 "metric_count": 1,
 "has_projects": true,
 "has_achievements": true,
 "has_metrics": true
}
6.2 Semantic features
{
 "technical_depth": 0.85,
 "impact_strength": 0.80,
 "specificity": 0.90,
 "leadership_signal": 0.30
}
Semantic features are signals only and must not bypass the scoring engine.
7. Resume Scoring Engine
Candidate Profile + Candidate Features + Scoring Configuration
                    -> Resume Scoring Engine
                    -> Score + Breakdown + Evidence
Dimension
Initial Weight
Skills
25%
Experience
25%
Projects
15%
Achievements
15%
Education
5%
ATS / Structure
10%
Completeness
5%

The weights are configurable starting values and must be stored as scoring configuration rather than scattered hard-coded constants.
8. Part 2 — Job Recommendation
Jobs may come from external APIs, feeds, partner sources, internal sources, or other permitted ingestion channels.
Job Source
  -> Job Ingestion
  -> Raw Job
  -> Job Parsing / Structuring
  -> Normalization
  -> Job Profile
9. Job Profile Contract
{
 "job_id": "job_123",
 "job_information": {
   "title": "Backend Software Engineer",
   "company": "ABC Technologies",
   "description": "We are looking for a Backend Software Engineer...",
   "employment_type": "full_time",
   "work_mode": "hybrid",
   "location": {"city": "Bangalore", "state": "Karnataka", "country": "India"},
   "salary_range": {"min": 1500000, "max": 2200000, "currency": "INR", "period": "year"}
 },
 "professional_requirements": {
   "experience": {"min_years": 3, "max_years": 6},
   "required_skills": ["Node.js", "PostgreSQL"],
   "preferred_skills": ["AWS", "Docker"],
   "education": [{"degree": "Bachelor's", "field_of_study": "Computer Science"}],
   "certifications": []
 },
 "responsibilities": [
   "Build scalable backend APIs",
   "Develop and maintain server-side services",
   "Design and optimize database systems",
   "Collaborate with frontend and product teams"
 ],
 "domains": ["SaaS", "E-commerce"],
 "metadata": {
   "source": "job_board",
   "source_job_id": "external_456",
   "job_url": "https://example.com/jobs/123",
   "posted_date": "2026-09-10",
   "expiry_date": null
 }
}
Design rules: required_skills and preferred_skills stay separate. Matching, embeddings, and ranking outputs do not belong in the Job Profile.
10. Semantic Matching and Embedding Strategy
Normalization solves canonical identity. The Knowledge Base stores explicit relationships. Embeddings provide semantic similarity. LLM handles ambiguous interpretation and language generation.
Candidate: "Built REST APIs using Express.js"
Job:       "Develop scalable backend APIs using Node.js"
                 -> embedding vectors
                 -> semantic similarity signal
Start V1 with a small, meaningful set of representations rather than creating an embedding for every field.
Candidate: Skills representation and overall profile representation.
Job: Skills representation and job/responsibilities representation.
Store embeddings and regenerate only when the underlying profile changes. Do not regenerate embeddings on every recommendation request.
11. Job Retrieval Pipeline
Large Job Corpus
     -> Basic Eligibility Filters
     -> Candidate-relevant subset
     -> Vector / semantic retrieval
     -> Top ~500 jobs
     -> Detailed Matching Engine
The ~500 value is configurable and should be tuned using latency/quality measurements.
12. Candidate ↔ Job Matching
The Matching Engine receives one Candidate Profile and one Job Profile at a time after retrieval.
Deterministic: exact canonical skill match, required/preferred skill coverage, experience, location, work mode, employment type, education, certifications.
Knowledge-based: explicit skill and role relationships.
Semantic: role similarity, responsibility similarity, project relevance, profile-to-job similarity.
13. Matching Feature Contract
{
 "candidate_id": "cand_123",
 "job_id": "job_123",
 "skill_match": {
   "required_coverage": 0.50,
   "preferred_coverage": 0.50,
   "matched_skills": ["Node.js"],
   "missing_required_skills": ["PostgreSQL"]
 },
 "experience_match": {
   "candidate_years": 3.5,
   "required_min_years": 3,
   "score": 1.0
 },
 "semantic_signals": {
   "role_similarity": 0.93,
   "responsibility_similarity": 0.91,
   "profile_similarity": 0.88
 },
 "constraint_signals": {
   "location_match": true,
   "work_mode_match": true,
   "employment_type_match": true
 }
}
These are signals/features, not the final score.
14. Job Match Scoring Engine
Candidate Profile + Job Profile + Matching Features + Scoring Configuration
                        -> Job Matching Engine
                        -> Match Score
Dimension
Initial Weight
Required skill match
40%
Experience match
20%
Role compatibility
15%
Responsibility relevance
15%
Domain compatibility
5%
Location / work-mode compatibility
5%

These values are configurable starting points and must be validated against evaluation data.
15. Ranking
Job A -> 91
Job B -> 87
Job C -> 83
Job D -> 79
     -> Sort descending -> Top N
Ranking should be deterministic for identical inputs and configurations, with score breakdown retained for debugging and evaluation.
16. Explanation and Suggestions — LLM #3
LLM #3 receives structured evidence rather than an unstructured set of jobs. It generates why the job is recommended, strongest matches, meaningful gaps, and actionable suggestions. It must not invent experience, claim missing skills exist, or alter the numerical score.
{
 "job_id": "job_123",
 "match_score": 91,
 "matched_skills": ["Node.js"],
 "missing_required_skills": ["PostgreSQL"],
 "experience_match": true,
 "role_similarity": 0.93,
 "responsibility_similarity": 0.91
}
17. Recommendation Result Contract
{
 "candidate_id": "cand_123",
 "recommendations": [
   {
     "job_id": "job_123",
     "rank": 1,
     "match_score": 91,
     "matched_skills": ["Node.js"],
     "missing_required_skills": ["PostgreSQL"],
     "explanation": {
       "summary": "Strong alignment with the backend role and experience level.",
       "strengths": [
         "Node.js experience",
         "3.5 years of backend experience",
         "REST API development"
       ],
       "gaps": ["PostgreSQL is required but not demonstrated"],
       "suggestions": [
         "Add relevant PostgreSQL experience to the profile if applicable."
       ]
     }
   }
 ]
}
18. Service Boundaries
Candidate Domain
├── Candidate Service
├── Resume Service
├── Document Parser
├── LLM Extraction Service
├── Normalization Service
├── Candidate Feature Service
└── Resume Scoring Service
Job Domain
├── Job Ingestion Service
├── Job Parsing / Structuring Service
├── Job Normalization Service
└── Job Profile Service
Recommendation Domain
├── Embedding Service
├── Vector Retrieval Service
├── Matching Service
├── Job Match Scoring Service
├── Ranking Service
└── Recommendation Explanation Service
These are logical boundaries. V1 can implement them as modules in one backend application rather than microservices.
19. API-Level Flow
POST /candidates/{candidate_id}/resumes
   -> create resume + upload
POST /resumes/{resume_id}/process
   -> parser -> LLM extraction -> normalization -> features
GET /candidates/{candidate_id}/profile
   -> canonical Candidate Profile
GET /candidates/{candidate_id}/resume-score
   -> deterministic Resume Score + breakdown
GET /candidates/{candidate_id}/recommendations
   -> filters -> vector retrieval -> matching -> scoring -> ranking -> explanations
Exact endpoint names and transport choices can be adapted to the existing backend conventions.
20. Persistence Model — Logical View
Candidate
  |
  +-- Resume
  +-- CandidateProfile
  +-- ResumeScore
  +-- CandidateFeatures
  +-- CandidateEmbeddings
Job
  |
  +-- JobProfile
  +-- JobEmbeddings
Candidate + Job
  |
  +-- MatchResult
21. Versioning and Reprocessing
AI-derived artifacts should be traceable to parser version, extraction prompt/schema version, normalization rules or Knowledge Base version, feature schema version, scoring configuration version, embedding model/version, and explanation prompt/version.
22. Error Handling and Confidence
Resume parsing failed -> FAILED_PARSING
LLM extraction failed -> FAILED_EXTRACTION
Normalization uncertain -> preserve value + internal unresolved state
Embedding unavailable -> rule-based retrieval fallback where possible
LLM explanation unavailable -> return score + evidence without explanation
23. Security / Data Handling Baseline
Authenticate candidate-owned profile access and authorize by candidate_id.
Protect resume files and private contact data.
Validate uploaded file types and limits.
Sanitize untrusted document content before downstream processing.
Log processing failures without unnecessarily logging full resume content.
24. V1 Implementation Order
Candidate entity and candidate_id.
Resume upload/storage.
PDF/DOCX parser.
Candidate Profile schema and persistence.
LLM #1 structured extraction.
Normalization and canonical skills.
Candidate Profile generation.
Deterministic feature extraction.
LLM #2 semantic feature extraction.
Resume scoring configuration.
Resume Scoring Engine.
Score + evidence API.
LLM #3 explanation/suggestions.
Job ingestion.
Job Profile schema.
Job parsing/structuring.
Job normalization.
Job persistence.
Embedding service.
Candidate and job embeddings.
Vector index/retrieval.
Candidate -> top-K job retrieval.
Candidate-job matching feature calculator.
Job Match Scoring Engine.
Ranking.
Recommendation Result contract/API.
Explanation generation.
Evaluation and regression suite.
25. Testing Strategy
25.1 Candidate extraction
missing sections
multiple jobs
duplicate skill aliases
unusual titles
projects with no explicit technology list
achievements with and without metrics
25.2 Normalization
ReactJS -> React
React.js -> React
React JS -> React
NodeJS -> Node.js
Mongo DB -> MongoDB
React Native -> React Native (must not become React)
25.3 Matching
Exact skill match.
Missing required skill.
Preferred skill missing.
Related skill relationship.
High role similarity.
Low role similarity.
Project responsibility similarity.
Experience below minimum.
Experience above requirement.
Location/work-mode mismatch.
25.4 Score determinism
For identical profile, features, configuration, and versioned inputs: same input must produce the same score. LLM variability must not directly determine the final numerical score.
26. Example — Full Execution
Candidate Resume
Backend Developer, 3.5 years
NodeJS, Express JS, Mongo DB
Built REST APIs handling 50K+ daily requests.
Job
Backend Software Engineer
3+ years
Node.js, PostgreSQL required
AWS preferred
Build scalable backend APIs.
Pipeline
Resume -> Parser -> LLM #1 -> Structured JSON -> Normalization
      -> Candidate Profile -> semantic representation
      -> Retrieval -> Matching -> Match Score -> Ranking -> LLM #3
The candidate satisfies the Node.js and experience signals, lacks the required PostgreSQL evidence, and has strong role/responsibility similarity. The explanation should state these facts without fabricating PostgreSQL experience.
27. What V1 Does Not Do
Recruiter-side bulk resume screening
Candidate application tracking
Hiring pipeline management
Interview scheduling
Recruiter dashboards
Model training from hiring outcomes
Autonomous application submission
28. Future Evolution
V1
Rule/weighted scoring
     -> evaluation data
     -> human/outcome labels
     -> ML scoring model
     -> hybrid rule + ML scoring
Profile and feature contracts should remain stable while scoring implementations evolve.
29. Final Implementation Checklist
☐ Candidate Profile contract
☐ Job Profile contract
☐ Candidate Feature contract
☐ Matching Feature contract
☐ Resume Score contract
☐ Recommendation Result contract
☐ Normalization rules interface
☐ Knowledge Base interface
☐ Embedding interface
☐ Scoring configuration
☐ Error/status model
☐ Versioning metadata
Implementation starting point: Candidate entity -> resume upload/storage -> parser -> Candidate Profile persistence. Do not begin with embeddings or ranking first; the Candidate Profile and normalization pipeline are the foundation for both major Phase 1 branches.
Phase 1 Implementation Specification v1

