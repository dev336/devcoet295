# Dynamic Sync Explanation

## Requirement
When Mainstreet, Avana, Avenue Living, Boardwalk, or another company adds/removes listings, the app should reflect changes.

## Implementation
The app now uses reactive dynamic syncing:

1. User searches in app.
2. Flask calls `/api/live-search`.
3. Backend fetches current public company listing pages.
4. It discovers listing/property URLs.
5. It validates exact URLs.
6. It removes invalid/dead/generic homepage URLs.
7. It filters/ranks results.
8. App displays current available source results.

## Removed listing handling
If a company removes a property page:
- validation detects 404/error/redirect/generic city page
- listing is hidden on next search/force refresh

## Added listing handling
If a company adds a listing and links it publicly from the source page:
- next live search discovers it
- app displays it after filtering

## Cache
Default cache is 60 seconds to avoid overloading websites.
Click **Force Refresh Sources** to bypass cache.

## Limitation
For perfect production accuracy, official APIs or data partnerships are required. This app uses live public-page fetching and source validation, which is the best practical approach for a student demo.
