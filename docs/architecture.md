Meridian Architecture

Version: 1.0

⸻

1. Vision

Purpose

Meridian is an AI-powered student growth platform designed to help students discover, evaluate, and pursue opportunities that move them closer to their long-term academic and career goals.

Students today have access to thousands of hackathons, scholarships, internships, fellowships, competitions, research programs, conferences, summer schools, and university opportunities. While information is abundant, personalized guidance is not. Most platforms simply display opportunities without understanding whether they are relevant, accessible, or strategically valuable for a particular student.

Meridian exists to solve this problem.

Rather than acting as another opportunity listing website, Meridian functions as an intelligent recommendation system that understands each student’s background, interests, skills, eligibility, timeline, and future aspirations before recommending opportunities.

The objective of Meridian is not to show the largest number of opportunities. The objective is to show the right opportunity, to the right student, at the right time, for the right reason.

Every recommendation should move the student one step closer to their long-term academic or professional goals.

⸻

Mission

Help every student discover the right opportunity at the right time for the right reason.

⸻

Long-Term Vision

Meridian is designed to become a lifelong academic companion rather than a simple recommendation platform.

The platform will gradually evolve beyond opportunity discovery to assist students throughout their educational journey, including university preparation, portfolio development, research opportunities, internships, scholarships, career planning, AI mentoring, and other personalized guidance.

Every feature added to Meridian should contribute toward helping students achieve their long-term goals.

⸻

Core Philosophy

Meridian does not begin by asking:

“What opportunities are available?”

Instead, Meridian begins by asking:

“Where does this student want to be in the future?”

Once Meridian understands a student’s destination, it works backwards to identify opportunities that help the student move toward that destination.

Recommendations are therefore goal-oriented rather than opportunity-oriented.

This philosophy differentiates Meridian from traditional opportunity listing platforms.

⸻

Core Principles

1. Goal Before Opportunity

The student’s long-term goals always come before the opportunity itself.

Recommendations should consider the student’s ambitions, academic plans, target universities, interests, and skills before evaluating available opportunities.

⸻

2. Filter Before Ranking

Meridian follows a two-stage recommendation process.

Stage 1 filters opportunities using objective eligibility criteria.

Stage 2 ranks only the opportunities that passed every eligibility requirement.

This prevents irrelevant opportunities from appearing in recommendations.

⸻

3. Explain Every Recommendation

Meridian should never behave like a black box.

Every recommendation must include a clear explanation describing why the opportunity was recommended.

Users should understand the reasoning behind every recommendation.

⸻

4. Think Long-Term

Meridian optimizes for long-term student success rather than short-term engagement.

Recommendations should contribute to building stronger university applications, better portfolios, meaningful experience, and long-term career growth.

⸻

5. Build for Growth

Every major component of Meridian should remain modular and independent.

Opportunity collectors, recommendation systems, databases, APIs, onboarding, and frontend components should be designed so that new features can be added without requiring major rewrites.

Scalability and maintainability are fundamental design goals.

⸻

User-Centered Recommendation Philosophy

Meridian is not designed to recommend the most popular opportunity.

Meridian is designed to recommend the opportunity that creates the greatest value for a specific student.

Every recommendation should answer the following question:

“Will participating in this opportunity meaningfully move this student closer to their long-term goals?”

If the answer is yes, Meridian should recommend it.

If the answer is no, Meridian should not recommend it regardless of popularity or prize value.

⸻

Recommendation Strategy

Meridian follows a two-stage recommendation architecture.

Stage 1 determines eligibility.

The recommendation engine first verifies whether an opportunity is genuinely suitable for the student.

Eligibility includes factors such as:

* Interest and tag relevance
* Age eligibility
* Geographic or online eligibility
* Application deadline

Only opportunities that satisfy the eligibility criteria proceed to the next stage.

Stage 2 prioritizes the eligible opportunities.

Once eligibility has been confirmed, Meridian ranks opportunities using additional signals such as prestige, prize value, quality, relevance to long-term goals, participant level, and other ranking factors.

This separation between filtering and ranking ensures recommendations remain both accurate and trustworthy.

⸻

Goal-Oriented Personalization

Meridian personalization extends beyond interests and skills.

During onboarding, students may optionally specify their long-term academic goals, including target universities, intended majors, application timeline, and career aspirations.

When available, this information becomes an important part of the recommendation process.

For example, two students with identical technical skills may receive different recommendations because their long-term academic goals differ.

Meridian therefore recommends opportunities based not only on who the student is today, but also on who the student intends to become.

⸻

Design Philosophy

Every engineering decision within Meridian should support one guiding principle:

Does this feature help students move closer to their long-term goals?

If the answer is yes, the feature belongs in Meridian.

If the answer is no, it should be reconsidered or postponed.

This principle ensures Meridian remains focused on its mission as it grows.