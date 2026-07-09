Meridian Recommendation Engine

Version: 1.0

⸻

Overview

The Recommendation Engine is the core intelligence of Meridian.

Its purpose is not to recommend the largest number of opportunities. Instead, its objective is to recommend the opportunities that provide the greatest long-term value for a specific student.

Unlike traditional recommendation systems that simply sort opportunities by popularity or prize money, Meridian evaluates opportunities based on the student’s complete profile, eligibility, long-term goals, and future aspirations.

The recommendation engine follows a two-stage architecture:

1. Eligibility Filtering
2. Opportunity Ranking

This separation ensures that only opportunities the student can realistically participate in are considered for ranking.

⸻

Recommendation Philosophy

Meridian follows one guiding principle:

Recommend opportunities that help students become who they want to become.

Every recommendation should support the student’s long-term academic or career journey.

Recommendations are goal-oriented rather than opportunity-oriented.

⸻

Recommendation Pipeline

The recommendation process follows the sequence below:

Student Profile

↓

Opportunity Database

↓

Eligibility Filter

↓

Ranking Engine

↓

Explanation Generator

↓

Final Recommendations

Every module has a single responsibility.

⸻

Stage 1 — Eligibility Filter

The eligibility filter removes opportunities that are not suitable for the student.

This stage is rule-based rather than score-based.

Every opportunity is evaluated using the following checklist.

⸻

1. Interest / Tag Match

The opportunity tags are compared with the student’s interests and skills.

Example:

Student Interests

* Artificial Intelligence
* Programming

Opportunity Tags

* Machine Learning
* AI
* Python

Result

Eligible

A weak or unrelated tag match may reduce ranking later but should first satisfy a minimum relevance threshold.

⸻

2. Age Eligibility

Meridian verifies whether the student satisfies the age requirements of the opportunity.

Example

Student

17 years old

Opportunity

Must be 18+

Result

Not Eligible

Age eligibility is a mandatory requirement.

⸻

3. Region Relevance

Region relevance determines whether a student can realistically participate.

Example

Student

India

Opportunity

Online

Result

Eligible

Example

Student

India

Opportunity

England

Offline Only

Result

Not Eligible

If an opportunity is accessible online, nationality alone should not disqualify the student.

⸻

4. Deadline Validation

Expired opportunities should never be recommended.

Meridian verifies that the opportunity deadline has not passed.

The engine may also prioritize opportunities with sufficient preparation time.

Example

Deadline

Tomorrow

Result

Low Priority

Example

Deadline

Two Months Away

Result

Eligible

⸻

Eligibility Result

Only opportunities that pass every required eligibility check proceed to Stage 2.

This prevents irrelevant recommendations.

⸻

Stage 2 — Ranking Engine

After eligibility has been confirmed, Meridian ranks opportunities according to their overall value for the student.

Ranking determines priority only.

Ranking never determines eligibility.

⸻

Ranking Factors

The ranking engine may consider multiple factors.

Goal Alignment

Measures how strongly an opportunity supports the student’s long-term goals.

Example

Target University

MIT

Opportunity

Prestigious AI Research Competition

Result

High Alignment

⸻

Target University Relevance

If the student specifies target universities, Meridian evaluates whether an opportunity strengthens applications to those universities.

Different universities emphasize different experiences.

This factor personalizes recommendations beyond interests alone.

⸻

Skill Alignment

Measures how well the opportunity matches the student’s existing skills.

A stronger match increases ranking.

⸻

Growth Potential

Some opportunities provide greater learning opportunities than others.

Meridian should favor opportunities that significantly improve the student’s profile.

⸻

Prestige

Highly respected opportunities may receive additional ranking weight.

Prestige should never override eligibility.

⸻

Prize Value

Prize value may contribute to ranking but should never dominate recommendations.

Educational value is generally more important than monetary rewards.

⸻

Participation Level

Large competitive events and smaller specialized opportunities each provide different benefits.

This information may be considered during ranking.

⸻

Freshness

Recently announced opportunities may receive a slight ranking boost.

⸻

Recommendation Score

Each eligible opportunity receives an overall recommendation score.

The exact scoring algorithm may evolve over time.

The score is an internal ranking value rather than a user-facing metric.

⸻

Explanation Generator

Every recommendation must include a clear explanation.

Meridian should never behave like a black box.

Example

Recommended because:

✓ Matches your AI interests

✓ Open to students in India

✓ Eligible for your age

✓ Relevant for your target universities

✓ Deadline in 42 days

Users should always understand why an opportunity appears in their recommendations.

⸻

Goal-Oriented Personalization

Meridian recommendations are based on more than interests.

The recommendation engine also considers:

* Academic Stage
* Application Timeline
* Target Universities
* Intended Major
* Career Goals
* Skills
* Interests

This allows two students with similar technical backgrounds to receive different recommendations based on their future ambitions.

⸻

Recommendation Output

Every recommendation should contain:

Opportunity

Recommendation Score

Explanation

Eligibility Status

Matching Factors

This standardized output allows the frontend to present recommendations consistently.

⸻

Future Recommendation Factors

The recommendation engine is designed for expansion.

Future ranking factors may include:

* Portfolio Strength
* Previous Participation History
* Student Experience Level
* Application Difficulty
* Estimated Time Commitment
* Community Reviews
* Success Stories
* AI-generated Opportunity Summaries

New factors should be added without redesigning the overall recommendation pipeline.

⸻

Design Principles

The recommendation engine follows these principles:

* Filter Before Ranking
* Goal-Oriented Personalization
* Explainable Recommendations
* Region Awareness
* Long-Term Student Growth
* Modular Scoring
* Scalability

Every future improvement should preserve these principles.

⸻

Future AI Integration

Future versions of Meridian may replace or enhance parts of the ranking engine using AI.

However, eligibility filtering should remain deterministic and transparent whenever possible.

AI should improve ranking quality rather than replace objective eligibility checks.

This ensures that recommendations remain trustworthy, understandable, and consistent.