# Exact Booking Redirect Fix

## Problem
Some results were opening the Avana Regina city page instead of the exact listing/property page.

## Fix
The app now filters out generic company/city URLs such as:
- `https://avanarentals.com/regina/`
- generic company search pages

Cards now follow this flow:

```text
Result Card
  ↓
View More
  ↓
Internal Detail Page
  ↓
Book Viewing / Inquiry on Original Listing Page
```

## Avana exact listing URLs added
- 2151 Anaquod Road 1-bedroom
- 2151 Anaquod Road 2-bedroom
- 4334B Keller Avenue 3-bedroom
- 5636B Vedette Road 1-bedroom
- 4900 Optimist Drive 3-bedroom
- 4224 Keller Avenue 2-bedroom
- 3030 Chuka Boulevard 3-bedroom

## Important
Some rental companies do not expose a separate unit-level booking URL for every unit. In those cases, the app opens the closest exact public property/listing page, not the generic homepage.
