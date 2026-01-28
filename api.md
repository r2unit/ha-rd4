# RD4 API Endpoints

Base URL: `https://api.rd4.nl` (or `https://data.rd4.nl`)

## Status Legend
- ✅ Available and tested
- ❌ Not available
- ⏳ Not yet tested
- 🔒 Requires authentication

## Waste Collection Endpoints

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/calendar` | GET | Get waste collection calendar | ⏳ |
| `/api/v1/calendar/{postalcode}` | GET | Get collection calendar by postal code | ⏳ |
| `/api/v1/calendar/{postalcode}/{housenumber}` | GET | Get collection calendar for specific address | ⏳ |
| `/api/v1/collection-dates` | GET | Get upcoming collection dates | ⏳ |
| `/api/v1/waste-types` | GET | Get list of waste types | ⏳ |
| `/api/v1/municipalities` | GET | Get list of municipalities | ⏳ |

## Container Management

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/containers` | GET | Get container information | ⏳ |
| `/api/v1/containers/{id}` | GET | Get specific container details | ⏳ |
| `/api/v1/underground-containers` | GET | Get underground container locations | ⏳ |

## Recycling Centers (Grondstoffenparken)

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/recycling-centers` | GET | Get list of recycling centers | ⏳ |
| `/api/v1/recycling-centers/{id}` | GET | Get specific center details | ⏳ |
| `/api/v1/recycling-centers/{id}/opening-hours` | GET | Get opening hours | ⏳ |

## Appointments

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/appointments` | GET | Get appointments | 🔒 |
| `/api/v1/appointments` | POST | Create new appointment | 🔒 |
| `/api/v1/appointments/{id}` | DELETE | Cancel appointment | 🔒 |
| `/api/v1/appointment-types` | GET | Get available appointment types | ⏳ |

## RD4 Pass (Milieupas)

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/pass` | GET | Get pass information | 🔒 |
| `/api/v1/pass/balance` | GET | Get pass balance | 🔒 |
| `/api/v1/pass/transactions` | GET | Get transaction history | 🔒 |

## Notifications

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/notifications` | GET | Get notifications | 🔒 |
| `/api/v1/notifications/subscribe` | POST | Subscribe to notifications | 🔒 |
| `/api/v1/notifications/unsubscribe` | POST | Unsubscribe from notifications | 🔒 |

## Waste Separation Guide

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/waste-guide` | GET | Get waste separation guide | ⏳ |
| `/api/v1/waste-guide/search` | GET | Search waste items | ⏳ |

## News and Updates

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/news` | GET | Get latest news | ⏳ |
| `/api/v1/news/{id}` | GET | Get specific news article | ⏳ |
| `/api/v1/alerts` | GET | Get service alerts | ⏳ |

## Authentication

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/v1/auth/login` | POST | Login to get access token | 🔒 |
| `/api/v1/auth/logout` | POST | Logout and invalidate token | 🔒 |
| `/api/v1/auth/refresh` | POST | Refresh access token | 🔒 |

## Notes

- Most endpoints require authentication via Bearer token
- Postal codes should be in Dutch format (e.g., "6411AB")
- Dates are typically in ISO 8601 format
- The API may use Dutch language for responses
- Rate limiting may apply

## Common Parameters

- `postalcode` - Dutch postal code (6 characters, no space)
- `housenumber` - House number
- `municipality` - Municipality ID or name
- `date` - Date in YYYY-MM-DD format
- `limit` - Number of results to return
- `offset` - Pagination offset

## Response Format

Responses are typically in JSON format:

```json
{
  "status": "success",
  "data": {},
  "message": ""
}
```

## Error Codes

- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `429` - Too Many Requests
- `500` - Internal Server Error
