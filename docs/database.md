Meridian Database Design

Version: 1.0

⸻

Overview

The Meridian database is designed to store student profiles, opportunities, recommendation data, and future AI-generated insights in a scalable and modular manner.

The database should remain independent of the recommendation engine, allowing recommendation algorithms to evolve without requiring structural database changes.

The system follows a relational design with clearly separated entities.

⸻

Core Database Structure

The database consists of the following primary collections (or tables):

Users

Opportunities

Recommendations

Saved Opportunities

Notifications

Activity History

Future AI Tables

Each collection has a single responsibility.

⸻

Users Table

The Users table stores every registered student’s profile.

Example fields:

User ID

Name

Email

Password (Encrypted)

Age

Country

Current Grade

Academic Stage

Application Timeline

Target Universities

Intended Major

Career Goal

Interests

Skills

Created At

Updated At

Every user should have a unique User ID.

⸻

Opportunities Table

The Opportunities table stores every standardized opportunity collected by Meridian.

Each opportunity follows the universal Opportunity model regardless of its source.

Fields include:

Opportunity ID

Title

Host

Source

URL

Description

Prize

Deadline

Location

Online / Offline

Eligibility

Minimum Age

Maximum Age

Tags

Participants

Thumbnail

Created At

Updated At

No recommendation-specific information should be stored here.

⸻

Recommendations Table

Recommendations are generated dynamically but may also be cached.

Each recommendation connects a user with an opportunity.

Fields:

Recommendation ID

User ID

Opportunity ID

Recommendation Score

Matching Factors

Explanation

Generated Time

This table allows Meridian to avoid recomputing recommendations unnecessarily.

⸻

Saved Opportunities Table

Students may bookmark opportunities.

Fields:

Save ID

User ID

Opportunity ID

Saved Time

This relationship allows one student to save many opportunities.

⸻

Notifications Table

Future notification support.

Examples:

New opportunity available

Deadline approaching

Application reminder

Recommendation update

Fields:

Notification ID

User ID

Type

Title

Message

Status

Created Time

Read Status

⸻

Activity History

Stores important user actions.

Examples:

Viewed Opportunity

Saved Opportunity

Removed Bookmark

Applied

Completed

Fields:

Activity ID

User ID

Activity Type

Opportunity ID

Timestamp

Activity history enables future AI personalization.

⸻

Future AI Tables

Future AI systems may require additional storage.

Possible tables include:

Resume Analysis

Essay Feedback

Portfolio Reviews

University Recommendations

Career Planning

These should remain independent of the existing database structure.

⸻

Relationships

One User

↓

Many Recommendations

One User

↓

Many Saved Opportunities

One Opportunity

↓

Many Recommendations

One Opportunity

↓

Many Saved Records

These relationships allow efficient querying without duplicating opportunity data.

⸻

Data Flow

Opportunity Sources

↓

Collectors

↓

Parser

↓

Cleaner

↓

Database

↓

Recommendation Engine

↓

Frontend API

↓

Student

The database acts as the central source of truth.

⸻

Database Principles

The database follows these principles:

Single Source of Truth

No Duplicate Opportunity Records

Independent Recommendation Engine

Scalable Relationships

Normalized Structure

Easy Expansion

Future AI Compatibility

Every new feature should integrate with the existing schema rather than replacing it.

⸻

Future Expansion

The database is designed to support future features without major redesign.

Possible future additions include:

University Profiles

Scholarship Profiles

Research Programs

Mentor Profiles

Portfolio Storage

Application Tracking

Calendar Events

AI Memory

Analytics

Because every entity has its own responsibility, new tables can be added independently while maintaining the overall architecture.