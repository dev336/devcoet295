# Reactive Live Search Design

## Goal
When the user searches, the app requests current public source pages from rental companies and displays live results.

## Flow

```text
User search
  ↓
Flutter/Web demo
  ↓
Flask /api/live-search
  ↓
Live fetcher searches multiple company pages in parallel
  ↓
Parser extracts listing cards/text where possible
  ↓
Filter and rank
  ↓
Return live results with source URLs and timestamps
```

## Sources
- Mainstreet Equity Regina page
- Avenue Living Regina page
- Avana Rentals Regina page
- Boardwalk Regina page

## Reliability
The fetcher uses:
- request timeouts
- cache
- parallel fetching
- source status reporting
- safe fallback to source-page link if listing cards are dynamic

## AI Improvements
The stronger assistant:
- searches live before answering
- extracts budget, bedroom count, location, pets, and parking
- ranks live results
- explains why listings match
- warns when price/availability is unknown
- redirects user to original source
