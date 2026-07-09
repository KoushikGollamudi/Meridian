Meridian System Architecture

Version: 1.0

⸻

Overview

Meridian is designed as a modular AI-powered platform that connects student profiles with educational and career opportunities through an intelligent recommendation engine.

The system is divided into independent components, each with a single responsibility. This modular architecture allows new opportunity sources, recommendation strategies, AI features, and frontend components to be added without requiring major changes to existing modules.

The overall architecture follows the flow below:

                   User
                     │
                     ▼
              User Onboarding
                     │
                     ▼
              User Profile Database
                     │
                     ▼
          Recommendation Engine
                     ▲
                     │
          Opportunity Database
                     ▲
                     │
      Opportunity Collectors (Scrapers)
                     ▲
                     │
        Devpost • Kaggle • MLH • Scholarships • Fellowships • More

⸻

User Model

Every user is represented by a standardized profile.

The recommendation engine should never depend directly on onboarding forms. Instead, it always receives a complete User object.

Example User fields:

User
Basic Information
    Name
    Age
    Country
    Grade
Academic Profile
    Academic Stage
    Application Timeline
    Target Universities
    Intended Major
    Career Goal
Skills
    Python
    Research
    Public Speaking
    Design
    Writing
    ...
Interests
    AI
    Robotics
    Physics
    Economics
    Business
    Medicine
    ...
Account Information
    Email
    Authentication
    Preferences

Future versions may include achievements, portfolio links, certifications, and extracurricular history.

⸻

Opportunity Model

Every opportunity source must produce exactly the same standardized Opportunity object.

Regardless of whether an opportunity comes from Devpost, Kaggle, MLH, a scholarship website, or another source, Meridian should treat it identically.

Example Opportunity fields:

Opportunity
Title
Host
URL
Description
Prize
Deadline
Location
Online / Offline
Eligibility
Age Requirement
Tags
Participants
Thumbnail
Source
Created Time
Updated Time

This standardization ensures that the recommendation engine remains independent of data sources.

⸻

Opportunity Collection Pipeline

Opportunity collection is separated into multiple stages.

Website
↓
Scraper
↓
Parser
↓
Cleaner
↓
Opportunity Object
↓
Database

Responsibilities:

Scraper

* Downloads webpage content.

Parser

* Extracts structured information.

Cleaner

* Standardizes formats (dates, locations, text, tags).

Database

* Stores standardized opportunities.

Each stage performs only one responsibility.

⸻

Recommendation Pipeline

Meridian uses a two-stage recommendation architecture.

Stage 1 — Eligibility Filter

The recommendation engine first determines whether an opportunity is suitable for a student.

Checks include:

* Interest / Tag Match
* Age Eligibility
* Region Eligibility
* Online / Offline Availability
* Deadline Validity

Only opportunities that pass all required eligibility checks continue.

⸻

Stage 2 — Ranking

Eligible opportunities are then ranked using additional information.

Possible ranking factors include:

* Goal Alignment
* Target University Relevance
* Prize Value
* Prestige
* Opportunity Quality
* Participant Level
* Freshness

Ranking determines priority, not eligibility.

⸻

Region Relevance

Region relevance is one of Meridian’s core features.

The system should determine whether an opportunity is realistically accessible to a student.

Examples:

Student
India
Opportunity
Online
Result
Eligible
Student
India
Opportunity
England
Offline Only
Result
Not Eligible

Region relevance should always be evaluated before ranking.

⸻

Recommendation Output

The recommendation engine should not simply return a score.

Instead, it should return:

Recommendation
Opportunity
Score
Explanation
Eligibility Status

Example explanation:

✓ Matches AI interests
✓ Eligible for your age
✓ Available online
✓ Relevant for your target universities
✓ Deadline in 32 days

Transparency is a fundamental design principle.

⸻

Backend Components

The backend is divided into independent modules.

Collectors
Parsers
Database
Recommendation Engine
Authentication
API
Utilities

Every module should have a single responsibility.

⸻

Frontend Components

The frontend communicates only with backend APIs.

Major screens include:

Authentication
Dashboard
Recommendations
Opportunity Details
Profile
Settings

The frontend should never contain recommendation logic.

⸻

AI Components

Meridian is designed around multiple specialized AI systems rather than a single AI model.

Examples:

* Recommendation AI
* Essay Assistant
* Resume Assistant
* Academic Mentor
* Career Planner

Each AI component should perform one well-defined task.

⸻

Data Flow

The complete system follows the sequence below:

Student Creates Profile
↓
Profile Stored
↓
Collectors Gather Opportunities
↓
Parser Creates Opportunity Objects
↓
Database Stores Opportunities
↓
Recommendation Engine Filters
↓
Recommendation Engine Ranks
↓
Recommendations Returned
↓
Student Explores Opportunities

⸻

Design Principles

The architecture follows these principles:

* Single Responsibility
* Modular Design
* Explainable Recommendations
* Filter Before Ranking
* Goal-Oriented Personalization
* Scalability
* Maintainability

Every new feature should integrate into the existing architecture rather than bypass it.

⸻

Future Expansion

The architecture is intentionally designed for growth.

Future modules may include:

* Research Opportunity Collectors
* Scholarship Collectors
* Internship Collectors
* University-Specific Recommendation Models
* AI Academic Advisor
* Portfolio Analyzer
* Resume Analyzer
* Essay Review System
* Notification System
* Calendar Integration
* Progress Tracking

These additions should integrate without requiring significant changes to the existing architecture.