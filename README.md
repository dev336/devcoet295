
# Expanded Regina Rental Sources Version

This version adds a wider source network for Regina rentals.

## Added sources

- Mainstreet Equity
- Avenue Living
- Avana Rentals
- Boardwalk
- Broadstreet Properties
- Deveraux Apartment Communities
- Rentals.ca
- RentFaster
- Kijiji Regina rental category
- Northview Residential REIT source page

## New endpoint

```text
/api/source-catalog
```

It shows all configured source websites.

## Important note

The app searches many public company/marketplace pages and uses exact source fallback pages to stay fast and usable. A perfect "all available rentals in Regina" feed requires official APIs or data partnerships from every company/marketplace. This project uses best-effort public-page discovery for a student demo.

---


# Dynamic Sync Final Version

This version is designed so listing changes on company websites can reflect in the app.

## How dynamic sync works

- Every search calls `/api/live-search`.
- The backend checks public company pages at request time.
- Avana `/listing/` pages are discovered dynamically from the current Regina page.
- Mainstreet, Avenue Living, and Boardwalk pages are parsed for current public property/listing links where available.
- Exact URLs are validated before showing.
- Removed/dead/redirected listings are hidden.
- Generic home/city pages are blocked from booking redirects.
- Cache is short by default: 60 seconds.
- The **Force Refresh Sources** button bypasses cache immediately.

## Important production note

Without official company APIs, no scraper can guarantee 100% perfect live accuracy for every website because websites can use JavaScript, anti-bot systems, or change HTML structure. This project uses the best practical student-project approach: live fetch + validation + short cache + source redirects.

## Best demo URL

```text
http://127.0.0.1:5000/live
```

Check status:

```text
http://127.0.0.1:5000/api/dynamic-sync-status
```


---

# Final Fixed AI + View More Flow

This version fixes the AI empty-results problem and changes the listing flow to **View More → Details → Book Viewing / Inquiry**. Use `http://127.0.0.1:5000/live` for demo.

Try AI questions:
- find 2 bedroom properties
- find me 3 bedroom houses
- find pet friendly 2 bedroom under $1600 with parking

---


# Property Rental Inquiry Assistant - Reactive Live Search Version

This version is upgraded to search rental company websites when the user searches, instead of depending only on pre-fed records.

## New reactive live features

- `/api/live-search` searches public rental source pages at request time.
- `/api/live-chat` searches live first, then the assistant ranks/recommends matches.
- `/live` provides a mobile-style live demo UI.
- Source status is shown for Mainstreet, Avenue Living, Avana, and Boardwalk.
- Live result timestamps show when data was fetched.
- Caching prevents repeated heavy requests but Force Refresh bypasses cache.
- AI assistant is stronger: it extracts budget, bedrooms, location, pets, and parking, then ranks listings.
- Gemini can be enabled with an API key, but the local strong assistant works without a key.

## Live demo

```bash
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python db.py
python app.py
```

Open:

```text
http://127.0.0.1:5000/live
```

API endpoint:

```text
http://127.0.0.1:5000/api/live-search?q=downtown&max_price=1600
```

AI live endpoint:

```text
POST http://127.0.0.1:5000/api/live-chat
```

Body:

```json
{
  "question": "Find pet friendly 2 bedroom under $1600 with parking"
}
```

## Honest technical note

A fully perfect live app requires official APIs or permission from each rental company. Some rental websites use JavaScript, anti-bot tools, or changing HTML, so this app uses robust best-effort live fetching and always links users to the original source to confirm availability and book/contact.


---

# Property Rental Inquiry Assistant - Final Delivery

**Type:** Mobile application with Flask backend API  
**Team:** Dev Patel, Arya Patel, Dhaval

## What this project does
This app helps renters find Regina rental properties from multiple sources in one place. Users can search/filter listings, view listing details, ask an AI rental assistant, and open the original listing website to contact/book a viewing.

## Final features included
- Flask REST API backend
- SQLite database with complete schema
- Core CRUD for properties
- Search/filter by rent, bedrooms, location, pets, parking, company, keyword
- Flutter mobile app source code
- Reliable Flask mobile-style demo page at `/demo`
- AI assistant endpoint with Gemini-ready integration and local fallback
- Property fetching/import module with safe demo source data
- Tests, docs, week-by-week evidence, database structure image

## Fast demo today
```bash
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python db.py
python app.py
```
Open:
```text
http://127.0.0.1:5000/demo
```
API:
```text
http://127.0.0.1:5000/api/properties
```

## Flutter app
```bash
cd mobile_app
flutter pub get
flutter run -d chrome
```
For Android emulator:
```bash
flutter create . --platforms=android
flutter run
```

## Optional Gemini
Create `backend/.env`:
```text
ENABLE_GEMINI=true
GEMINI_API_KEY=your_key_here
```
Without Gemini key, the local assistant still works.

## Important note about website fetching
The app includes a property fetching/import module. For demo reliability and compliance, it uses safe demo data by default. Live scraping should only be enabled after checking robots.txt and terms of use for each website.
