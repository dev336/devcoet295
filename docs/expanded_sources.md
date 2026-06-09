# Expanded Sources

The app now includes a broader Regina rental source network.

## Configured company websites
- Mainstreet Equity
- Avenue Living
- Avana Rentals
- Boardwalk
- Broadstreet Properties
- Deveraux Apartment Communities
- Northview Residential REIT

## Configured marketplace websites
- Rentals.ca
- RentFaster
- Kijiji Regina Apartments/Condos

## How it works
1. User searches.
2. `/api/live-search` checks configured websites with short timeouts.
3. The app discovers links where public HTML exposes them.
4. The app combines discovered links with exact property/source fallback pages.
5. Results are filtered and ranked.
6. User clicks View More, then Book Viewing / Inquiry.

## Limitation
No student scraper can guarantee every current rental in Regina without official APIs or database partnerships. Some websites use JavaScript, anti-bot systems, and private APIs. The app uses public pages only and links users back to original sources.
