# Fast Stable Fix

## Problem
The app was staying on "Searching live sources and ranking listings..." because live validation/fetching could take too long.

## Fix
This version uses:
- very short website request timeout
- short cache
- exact listing/property fallback results
- client-side timeout handling
- AI fallback that always returns matches when the backend is running

## Dynamic behavior
The app still attempts live discovery when searching. If company sites are slow, blocked, or JavaScript-heavy, the app immediately falls back to exact property/listing pages so the demo still works.

## Demo
Open:
```text
http://127.0.0.1:5000/live
```

Try:
```text
2 bedrooms
3 bedroom houses
Avana
downtown
```
