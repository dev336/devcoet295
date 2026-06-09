# Fixed AI and User Flow

## AI fix
The assistant now uses live search results plus exact public property-page fallback results. This prevents empty responses when a rental company website is JavaScript-heavy and does not expose listing cards.

## User flow fix
Cards now use **View More**, not direct booking. The internal detail page shows all details and then has **Book Viewing / Inquiry on Original Website** at the bottom.

```text
Search/AI result → View More → Internal detail page → Book Viewing / Inquiry on Original Website
```

## Original URL behavior
When the original website exposes an exact property URL, the app uses it. If a website does not expose a unit-level booking URL in public HTML, the app opens the closest exact public property page where the renter can confirm availability and inquire.
