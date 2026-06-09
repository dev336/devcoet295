# Live Demo Script

1. Start backend:
```bash
cd backend
venv\Scripts\activate
python db.py
python app.py
```

2. Open:
```text
http://127.0.0.1:5000/live
```

3. Click **Search Live Listings**.

4. Show source status cards:
- Mainstreet Equity
- Avenue Living
- Avana Rentals
- Boardwalk

5. Search examples:
```text
downtown
```
```text
Avana
```
```text
parking
```

6. Click **Force Refresh Sources** to bypass cache.

7. Open AI tab and ask:
```text
Find pet friendly 2 bedroom under $1600 with parking
```

8. Explain:
- The app searches live first.
- AI ranks matches.
- User confirms availability on original source website.
