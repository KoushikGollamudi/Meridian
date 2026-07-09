Meridian API Design

Version: 1.0

⸻

Overview

The Meridian API provides communication between the frontend and backend.

The frontend should never communicate directly with the database.

All requests pass through the backend API.

The API is responsible for:

* Authentication
* User management
* Opportunity retrieval
* Personalized recommendations
* Search
* Bookmarks
* Notifications
* Future AI services

The API follows REST principles.

⸻

Authentication

Register User

POST

/api/auth/register

Purpose

Creates a new Meridian account.

Request

Name

Email

Password

Response

User ID

Authentication Token

⸻

Login

POST

/api/auth/login

Purpose

Authenticates an existing user.

Response

Authentication Token

User Profile

⸻

Logout

POST

/api/auth/logout

Purpose

Ends the current session.

⸻

User APIs

Get User Profile

GET

/api/user/profile

Returns

Complete user profile.

⸻

Update Profile

PUT

/api/user/profile

Allows updating

Skills

Interests

Target Universities

Timeline

Academic Information

Preferences

⸻

Delete Account

DELETE

/api/user

Deletes the account permanently.

⸻

Opportunity APIs

Get Opportunities

GET

/api/opportunities

Returns

List of opportunities.

Supports pagination.

⸻

Opportunity Details

GET

/api/opportunities/{id}

Returns

Complete opportunity information.

Includes

Title

Description

Prize

Deadline

Location

Eligibility

Tags

Participants

Host

Source

Thumbnail

⸻

Search Opportunities

GET

/api/opportunities/search

Supports filtering by

Keyword

Tags

Country

Source

Deadline

Online

⸻

Recommendation APIs

Get Recommendations

GET

/api/recommendations

Returns

Personalized recommendations.

Each recommendation contains

Opportunity

Recommendation Score

Explanation

Matching Factors

Eligibility Status

⸻

Refresh Recommendations

POST

/api/recommendations/refresh

Forces the recommendation engine to generate updated recommendations.

⸻

Bookmark APIs

Save Opportunity

POST

/api/bookmarks

Adds an opportunity to the user’s saved list.

⸻

Remove Bookmark

DELETE

/api/bookmarks/{id}

Removes a saved opportunity.

⸻

Get Saved Opportunities

GET

/api/bookmarks

Returns all bookmarked opportunities.

⸻

Notification APIs

Get Notifications

GET

/api/notifications

Returns

User notifications.

⸻

Mark Notification Read

PUT

/api/notifications/{id}

Updates notification status.

⸻

AI APIs (Future)

These endpoints are reserved for future AI functionality.

Examples

Essay Review

Resume Analysis

Portfolio Review

University Advisor

Career Planning

Each AI system should expose its own independent endpoint.

⸻

Standard Response Format

Every successful API response should follow a consistent structure.

Example

Success

Data

Message

Timestamp

Every error response should include

Success

Error Code

Message

Timestamp

This standardization simplifies frontend development.

⸻

Security

The API should require authentication for all user-specific endpoints.

Passwords should never be stored in plain text.

Authentication tokens should expire after a configurable period.

Sensitive operations should require authenticated requests.

⸻

Versioning

The API should support future versioning.

Example

/api/v1/…

Future versions should not break existing clients whenever possible.

⸻

Design Principles

The Meridian API follows these principles:

Single Responsibility

RESTful Design

Consistent Responses

Secure Authentication

Scalable Endpoints

Independent Services

Future AI Compatibility

The frontend should rely only on documented API endpoints rather than direct database access.

⸻

Future Expansion

Future endpoints may include:

University Recommendations

Application Tracking

Calendar Integration

Research Matching

Mentor Chat

AI Coach

Progress Analytics

These services should integrate without changing existing endpoints.