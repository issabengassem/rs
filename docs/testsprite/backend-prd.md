# ReserveCut Backend — TestSprite Product Requirements

## 1. Product purpose

ReserveCut is a salon discovery and appointment platform. Public users can browse salons, services, images, ratings, and reviews. Registered users have one of two roles: `CLIENT` or `OWNER`. Authenticated clients can book and manage appointments and publish one review per salon. Owners can create salons, define services, inspect salon appointments, create appointments for clients, and change appointment status.

This document describes the behavior currently implemented in the Spring Boot codebase. It is test context, not an assertion that every authorization boundary is ideally designed.

## 2. Runtime and API conventions

- Local API base URL: `http://localhost:8080`.
- Persistence: MySQL database `reservecut` in normal local development.
- Content type: JSON except image download/proxy endpoints and multipart image upload.
- Authentication: JWT in `Authorization: Bearer <accessToken>`.
- Roles: `CLIENT`, `OWNER`.
- Appointment statuses: `PENDING`, `CONFIRMED`, `CANCELLED`.
- Dates: appointment creation requires `yyyy-MM-dd'T'HH:mm`; service availability lookup accepts a `yyyy-MM-dd` query date.
- Validation failures return HTTP 400 with field-level errors. Missing referenced users, salons, services, appointments, and reviews return HTTP 404. Other business-rule exceptions generally map to HTTP 400.
- Springdoc/Swagger is not installed. There is no runtime `/v3/api-docs` route; use `openapi.yaml` beside this document.

## 3. Authentication and users

### Registration

- A user registers with name, unique valid email, password, phone, and role.
- Duplicate email registration must fail.
- Passwords are encoded before persistence and never returned.
- Email verification has been removed; newly registered users are immediately marked verified.

### Email/password login

- Login accepts email and password.
- Correct credentials return an application JWT plus the current user DTO.
- Unknown email or incorrect password returns HTTP 401.
- The JWT identifies the user by email and carries role information used by Spring Security.

### Google authentication

- `GET /api/auth/google` describes the OAuth redirect and ID-token alternatives.
- `POST /api/auth/google` accepts either `idToken` or `credential`, verifies it with Google's token-info endpoint, requires the configured client ID as audience, and rejects an unverified/missing email.
- An existing account is reused by email. A new Google user is created as `CLIENT`, with a placeholder phone and encoded generated password.
- Success returns the same application JWT/user shape as password login.
- `GET /api/users/oauth-callback` is a legacy placeholder and returns 501.

### User management

- Authenticated callers can list users, fetch by ID, update name/email/phone/role, delete by ID, and list by role.
- Current implementation requires authentication but does not enforce self-only or owner/admin authorization at controller/service level.

## 4. Salon discovery and owner flow

### Public discovery

- Anyone can list all salons or fetch one salon.
- Salons can be queried by city, owner ID, partial name search, or combined optional filters: name, service ID, and city.
- With no filter values, the filter endpoint returns all matching repository results (normally all salons).
- Salon responses include owner metadata, opening/closing times, optional image path/URL, and optional coordinates.

### Salon management

- Creating a salon requires name, address, city, phone, opening time, closing time, and an existing `ownerId`.
- The referenced user must have role `OWNER`; otherwise creation fails.
- Updates replace salon business fields and may change the owner, subject to service validation.
- Authenticated callers can delete salons.
- An image can be uploaded as multipart field `image`; it must be non-empty, have an `image/*` content type, and be at most 5 MiB.
- An image can instead be set by URL; the URL must start with `http://` or `https://`.
- Current implementation authenticates mutation routes but does not verify that the authenticated owner owns the target salon.

## 5. Salon services

- Public users can list all services, fetch a service, list services for a salon, or filter by maximum price.
- Service creation requires name, positive price, positive duration in minutes, and an existing salon ID.
- Service update applies the same constraints and can associate the service with a salon.
- Authenticated callers can create, update, and delete services.
- Current implementation does not enforce target-salon ownership for mutations.

## 6. Appointment flows

### Client booking

- An authenticated caller creates an appointment with appointment date/time, client ID, salon ID, and service ID; notes are optional.
- The client record must exist and have role `CLIENT` or `OWNER`.
- The salon and service must exist.
- The service must belong to the selected salon.
- If status is omitted, persistence defaults it to `PENDING`.

### Owner booking and management

- `POST /api/appointments/owner-create` currently delegates to the same creation logic as normal booking.
- Authenticated callers can list all appointments or query by appointment ID, client ID, salon ID, status, or service ID.
- Service lookup can be restricted to a calendar date and returns appointments between start and end of that day.
- Status can be set to `PENDING`, `CONFIRMED`, or `CANCELLED`.
- The cancel route always sets `CANCELLED`; the delete route permanently removes the record.
- Current implementation requires authentication but does not enforce that the caller is the referenced client or owns the referenced salon.
- There is currently no collision check, opening-hours validation, past-date rejection, or duration overlap prevention in the service layer.

## 7. Reviews and ratings

- Salon review lists and rating statistics are public.
- Reviews are returned newest first.
- Statistics return `averageRating`, rounded to one decimal, and `totalReviews`; no reviews yields `0.0` and `0`.
- An authenticated user can create a review with salon ID, rating from 1 through 5, and optional comment of 3–1000 characters.
- A user may review a given salon only once; a duplicate returns HTTP 409.
- A review can only be deleted by the user who created it; another user receives HTTP 403.
- The authenticated review-check route reports whether the current user has reviewed a salon using canonical field `reviewed` and backward-compatible alias `hasReviewed`.

## 8. Files and imports

- Stored salon images are served inline with detected media type.
- The external-image proxy only accepts HTTPS URLs hosted on `googleusercontent.com` or a subdomain, requires an image response, follows redirects, and caches successful content publicly for seven days.
- Authenticated callers can import salon records from a CSV path on the backend filesystem using an existing owner ID.
- The importer skips rows without phone or image, derives broad opening/closing times from source columns, and defaults to 09:00–19:00 when hours cannot be parsed.

## 9. Security matrix as implemented

Public routes:

- `/`, `/api/health`, `/api/auth/**`, `/api/users/register`, `/api/users/login`.
- All GET requests under `/api/files/**`, `/api/salons/**`, and `/api/services/**`.
- GET salon reviews and rating statistics.

All other routes require a valid Bearer JWT. Method-level role checks are not currently present, so TestSprite should separately test both the expected authentication gate and the known absence of object-level/role-level restrictions.

## 10. High-value acceptance scenarios

1. Register distinct client and owner accounts; reject duplicate email and invalid DTO fields.
2. Log in each account; confirm returned JWT accesses a protected route while missing/invalid JWT is rejected.
3. Create a salon for the owner; reject a salon whose `ownerId` references a client.
4. Create multiple salon services; reject zero/negative price or duration and nonexistent salon IDs.
5. Verify salon search by name, city lookup, owner lookup, maximum service price, and combined filters.
6. Create a valid appointment and confirm default `PENDING` status; reject a service belonging to another salon.
7. Query appointments by client, salon, status, service, and service/date; then confirm, cancel, and delete the appointment.
8. Create a 1–5 star review; reject out-of-range ratings and a second review by the same user for the same salon.
9. Verify rating count/average and ensure a different user cannot delete the review.
10. Reject empty, non-image, and over-5-MiB salon uploads; accept a valid image.
11. Reject external image proxy requests using HTTP, non-Google hosts, or non-image content.
12. Confirm protected mutation endpoints reject anonymous requests, and record object-level authorization gaps as security findings rather than assumed intended behavior.

## 11. Test data and cleanup guidance

- Use unique email addresses per run.
- Create an owner before its salon, a salon before its services, and all referenced records before appointments/reviews.
- Capture returned IDs and JWTs as TestSprite variables.
- Cleanup in reverse dependency order: reviews and appointments, services, salons, then users.
- Avoid running destructive tests against production data; use a disposable TestSprite database or dedicated test records.
