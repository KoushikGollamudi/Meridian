# Meridian Strategy

## Vision

Meridian is not another opportunity aggregator.

Meridian is an AI-powered intelligence platform that continuously discovers, understands, evaluates, and recommends the world's best academic and professional opportunities for every student individually.

Instead of simply collecting hackathons, competitions, scholarships, internships, fellowships, research programs, and conferences into one database, Meridian understands both the opportunity and the student before making recommendations.

Its long-term goal is to become the world's most intelligent opportunity discovery engine.

---

# Why Meridian Exists

Current opportunity platforms solve only one problem:

> "Here are all the opportunities."

Students still have to spend hours asking:

- Am I eligible?
- Is this worth my time?
- Does this help my university applications?
- Is it online?
- Can I participate from my country?
- Is the deadline too close?
- Is this better than another competition?

Meridian answers these questions automatically.

---

# Problems with Existing Platforms

## 1. Platform Lock-In

Platforms such as Devpost, Devfolio, and Unstop earn revenue by keeping users inside their own ecosystems.

Because of this:

- APIs are limited
- Scrapers are blocked
- External aggregation is discouraged

This prevents students from discovering opportunities across multiple platforms in one place.

---

## 2. Fragile Web Scraping

Most existing aggregators rely entirely on HTML scraping.

Whenever:

- website layouts change,
- CSS selectors change,
- anti-bot systems update,

the entire pipeline breaks.

Many open-source trackers become unusable after only a small frontend update.

---

## 3. Keyword-Based Filtering

Most trackers rely on exact keyword matching.

For example:

"Under 18"

If an opportunity instead says:

- High school students
- Secondary education
- Pre-university students

the tracker often fails to recognize eligibility.

The same problem exists for regions:

- APAC
- Europe
- Global
- EU

Many relevant opportunities are incorrectly filtered out.

---

## 4. Delayed Updates

Most aggregators crawl once every 12–24 hours.

Students frequently miss:

- limited registration slots
- newly announced hackathons
- deadline changes

because updates arrive too late.

---

## 5. Poor Personalization

Most platforms recommend opportunities using only:

- category
- tags
- popularity

They do not understand:

- student goals
- university ambitions
- age
- nationality
- skill level
- timeline

---

## Meridian's Solution

Meridian combines traditional data collection with AI reasoning.

Instead of asking:

> "Does this opportunity contain the keyword?"

Meridian asks:

> "Would this opportunity genuinely benefit this student?"

---

# Design Principles

## 1. Hybrid Data Collection

Meridian never depends on one source.

It combines:

- Official APIs
- Internal JSON endpoints
- HTML scraping
- Community submissions

If one source breaks, the ecosystem continues functioning.

---

## 2. AI-Powered Parsing

Whenever Meridian encounters an opportunity description, it uses AI to extract structured information such as:

- age eligibility
- education level
- nationality restrictions
- region
- online/offline
- deadlines
- prizes
- team requirements

Instead of relying only on manually written rules.

---

## 3. Semantic Eligibility

Meridian understands meaning instead of keywords.

Example:

Instead of searching for:

"Under 18"

Meridian recognizes that:

- High School Students
- Pre-University Students
- Secondary School Students

all represent similar eligibility groups.

---

## 4. Intelligent Recommendation

Meridian builds recommendations using multiple factors.

Examples include:

- Skills
- Interests
- Nationality
- Age
- Education level
- Online availability
- Deadline distance
- University goals
- Competition prestige
- Opportunity quality

Each recommendation is ranked instead of simply filtered.

---

## 5. Loose Constraint Matching

Instead of matching only exact locations,

Meridian understands relationships.

Example:

If a user is located in Germany:

Relevant opportunities may include:

- Germany
- Europe
- European Union
- Global
- Online

This prevents valuable opportunities from being accidentally hidden.

---

## 6. Three-Tier Update System

### Tier 1

Instant updates

- Community submissions
- Official partner APIs

---

### Tier 2

High-frequency updates

Every 1–2 hours

Checks:

- newly posted opportunities
- recently updated pages

without crawling entire websites.

---

### Tier 3

Deep synchronization

Runs once daily.

Verifies:

- deadline changes
- prize updates
- eligibility updates
- hidden opportunities

---

## 7. Community Contributions

Meridian allows users and organizers to submit opportunities.

Community submissions become part of the verification pipeline before publication.

This reduces dependence on scraping alone.

---

# Student-Centered Philosophy

Meridian begins with understanding the student.

During onboarding it collects information such as:

- Name
- Age
- Nationality
- Grade
- Skills
- Interests
- University timeline
- Dream university (optional)

This information becomes long-term context for recommendations.

If a student dreams of MIT,

Meridian prioritizes opportunities historically valued by MIT admissions.

If another student has no preferred university,

Meridian focuses purely on skills and interests.

---

# Long-Term Vision

Meridian should eventually become the intelligence layer connecting students to opportunities worldwide.

Rather than becoming another opportunity website,

Meridian should become the platform that understands opportunities better than anyone else.

The competitive advantage is not collecting more data.

The competitive advantage is understanding that data better than every existing platform.