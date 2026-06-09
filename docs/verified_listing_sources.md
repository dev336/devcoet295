# Verified Public Listing Sources

This version improves the project by using real public listing/company pages from multiple Regina rental companies.

## Included source companies

- Mainstreet Equity Regina apartment pages
- Avenue Living Regina residential pages
- Avana Rentals Regina listings
- Boardwalk Regina apartment/townhome pages

## Important accuracy note

Rental listings change frequently. The app stores verified source-page records and redirects users to the original listing URL to confirm current price, availability, and booking details.

## Source URLs used in seeded database

- Mainstreet Equity — Queen City Apartments: https://www.mainst.biz/apartments/regina/queen-city
- Mainstreet Equity — Rose Apartments: https://www.mainst.biz/apartments/regina/rose-apartments
- Mainstreet Equity — Par 2935 Apartments: https://www.mainst.biz/apartments/regina/par-2935-
- Avenue Living — Reed Manor: https://www.avenueliving.ca/residential/reed-manor
- Avenue Living — Mosaic Manor: https://www.avenueliving.ca/residential/mosaic-manor
- Avenue Living — Mackenzie Manor: https://www.avenueliving.ca/residential/mackenzie-manor
- Avenue Living — Retallack Apartments: https://www.avenueliving.ca/residential/retallack-apartments
- Avenue Living — Westwood Apartments: https://www.avenueliving.ca/residential/westwood-apartments-regina
- Avenue Living — Lord Robinson Apartments: https://www.avenueliving.ca/residential/lord-robinson-apartments
- Avana Rentals — Aurora Anaquod Road: https://avanarentals.com/regina/aurora-anaquod-road
- Avana Rentals — Avana Regina - 4900 Optimist Drive: https://avanarentals.com/regina/
- Avana Rentals — Avana Regina - 5636B Vedette Road: https://avanarentals.com/regina/
- Avana Rentals — Avana Regina - East 1 Green Bank Road: https://avanarentals.com/regina/
- Boardwalk — Centennial South: https://www.bwalk.com/en-ca/apartments-for-rent-in-regina/hillsdale/centennial-south
- Boardwalk — Pines Edge: https://www.bwalk.com/en-ca/apartments-for-rent-in-regina/normanview/pines-edge
- Boardwalk — Eastside Estates: https://www.bwalk.com/en-ca/apartments-for-rent-in-regina/glencairn/eastside-estates
- Boardwalk — Greenbriar Apartments: https://www.bwalk.com/en-ca/apartments-for-rent-in-regina/normanview/greenbriar-apartments

## Fetching implementation

The `/api/fetch/import` endpoint imports/refreshes listings from `backend/data/verified_public_listings.json`.

Optional live fetching can be enabled using:

```text
ENABLE_LIVE_FETCH=true
```

Live fetching currently attempts lightweight parsing for Avana's Regina page and falls back to verified public-source data if a page changes or blocks requests.
