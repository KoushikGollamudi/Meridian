AGENTS.md

Meridian AI Development Guide

Purpose

This document provides instructions for AI coding agents (Codex, ChatGPT, Claude Code, Cursor, etc.) working on the Meridian repository.

Read this file completely before making any modifications.

⸻

What is Meridian?

Meridian is an intelligent opportunity discovery and recommendation platform.

Its purpose is to help students discover competitions, scholarships, internships, hackathons, research programs, fellowships, grants, and other high-value opportunities that match their personal profile.

Meridian is NOT simply an opportunity aggregator.

Meridian’s primary value comes from intelligent recommendations.

⸻

Core Product Philosophy

Traditional platforms only collect opportunities.

Meridian understands both:

* the student
* the opportunity

and recommends opportunities that are genuinely relevant.

Every recommendation must answer:

Why is this opportunity right for this student?

⸻

Long-Term Vision

Meridian should become the world’s most intelligent opportunity recommendation platform.

Eventually it should:

* understand natural language opportunity descriptions
* understand student goals
* predict relevance
* explain every recommendation
* continuously improve recommendations

⸻

Architecture Philosophy

The project is intentionally modular.

Each module has exactly one responsibility.

Do not combine unrelated responsibilities into a single file.

Prefer many small modules over one large module.

⸻

Repository Structure

Current high-level structure:

backend/
frontend/
docs/

Backend contains:

* models
* collectors
* recommendation
* database
* api
* utils

⸻

Recommendation Engine Philosophy

The recommendation engine is the heart of Meridian.

It is more important than the scrapers.

Every recommendation should be explainable.

Avoid black-box logic whenever possible.

⸻

Recommendation Pipeline

The recommendation pipeline should follow this order:

User

↓

Skill Analysis

↓

Eligibility Analysis

↓

Location Analysis

↓

Deadline Analysis

↓

University Relevance

↓

Final Weighted Score

↓

Recommendation

⸻

Data Collection Philosophy

Meridian should never rely on a single source.

Preferred strategy:

1. Official APIs
2. Internal JSON endpoints
3. HTML scraping
4. Community submissions

Scraping HTML should always be considered a fallback.

⸻

Opportunity Parsing

Avoid keyword matching.

Prefer semantic understanding.

Eventually LLMs should extract:

* age requirements
* eligibility
* region
* education level
* deadlines
* prizes
* online/offline
* tags

⸻

Matching Philosophy

Never rely on exact keywords.

Example:

“Pre-University”

should be understood as

“High School”

Likewise:

“Artificial Intelligence”

should match

“AI”

Future implementations should use semantic matching instead of exact string matching.

⸻

Region Matching

Use loose constraints instead of strict constraints.

Example:

Germany

↓

Europe

↓

Global

↓

Online

The recommendation engine should understand hierarchical regions.

⸻

Update Strategy

Meridian uses a three-tier update architecture.

Tier 1

Instant partner updates

Tier 2

Frequent incremental collectors

Tier 3

Daily deep synchronization

⸻

Coding Standards

Use descriptive names.

Avoid abbreviations.

Write docstrings.

Keep functions small.

Keep modules focused.

Avoid duplicated logic.

Prefer composition over large classes.

⸻

Before Creating New Files

Before adding a new module:

Ask:

Can this responsibility fit inside an existing module?

Avoid unnecessary file creation.

⸻

Before Refactoring

Do not redesign the architecture unless explicitly instructed.

Improve existing architecture instead.

⸻

Documentation

Whenever a significant architectural change is made:

Update the relevant documentation inside docs/.

⸻

Testing

Every major feature should compile successfully.

Whenever appropriate:

* add tests
* preserve backwards compatibility
* avoid breaking imports

⸻

AI Rules

Before writing code:

1. Read this AGENTS.md file.
2. Read docs/.
3. Read the existing implementation.
4. Understand the architecture.
5. Then modify code.

Never assume architecture.

Read first.

⸻

Things to Avoid

Do NOT:

* redesign the project
* rename major modules without reason
* introduce unnecessary frameworks
* duplicate existing logic
* hardcode values that belong in configuration

⸻

Current Milestone

Current Milestone:

Milestone 3

Recommendation Engine

Current objective:

Build the first deterministic recommendation engine before introducing AI.

No embeddings.

No LLM recommendations.

No vector databases yet.

Build a clean, modular, explainable recommendation system first.

⸻

Definition of Done

A task is complete only if:

* code compiles
* architecture remains modular
* documentation stays consistent
* existing functionality is preserved
* the implementation follows Meridian’s philosophy

⸻

Final Principle

Always optimize for long-term maintainability over short-term speed.

Meridian is intended to become a production-quality software platform, not a tutorial project.

Meridian Design Principles

The following principles define Meridian’s competitive advantage and should guide all future development.

1. Meridian is not an opportunity aggregator

Meridian’s primary value is intelligent recommendation, not simply collecting opportunities.

If a design choice improves recommendation quality over increasing the number of opportunities, prioritize recommendation quality.

⸻

2. Prefer Hybrid Data Collection

When collecting opportunities, use the following priority:

1. Official APIs
2. Internal JSON/API endpoints used by websites
3. HTML scraping
4. Community submissions

HTML scraping should always be treated as a fallback because website layouts change frequently.

⸻

3. Use AI to Understand Opportunities

Meridian should not depend on manually written keyword rules.

When possible, AI should extract structured information from raw opportunity descriptions, including:

* eligibility
* age
* education level
* region
* deadlines
* prizes
* online/offline
* tags

⸻

4. Use Semantic Matching

Avoid exact keyword matching whenever possible.

Examples:

* “AI” ≈ “Artificial Intelligence”
* “High School” ≈ “Pre-University”
* “Machine Learning” is closely related to “Deep Learning”

The recommendation engine should understand meaning rather than exact wording.

⸻

5. Use Hierarchical Region Matching

Location matching should be flexible.

For example:

India

↓

Asia

↓

Global

↓

Online

A user searching within India should also be considered for Asia-wide, Global, and Online opportunities when appropriate.

⸻

6. Three-Tier Update Architecture

Meridian should use three update layers:

Tier 1

* Instant partner and verified community submissions

Tier 2

* Frequent incremental collectors checking only newly added opportunities

Tier 3

* Full nightly synchronization to verify and update all stored opportunities

⸻

7. Build an Open Ecosystem

Meridian should eventually expose APIs and integrations that allow developers, schools, Discord communities, and student organizations to build on top of Meridian.

The goal is to encourage adoption through openness rather than relying solely on marketing.

⸻

8. Explain Every Recommendation

Every recommendation should answer:

“Why is this opportunity recommended for this student?”

Recommendations should be transparent and explainable rather than black-box outputs.