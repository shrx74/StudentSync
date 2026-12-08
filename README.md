# StudentSync

StudentSync helps students manage their classes, work shifts and finances in one place.

## Database
Uses PostgreSQL. Create a database, then create `backend/.env`:
```
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/studentsync
```
Create the tables and demo data once:
```
cd backend
psql -U postgres -d studentsync -f database/schema.sql
python seed.py
```

## Backend
```
pip install -r requirements.txt
cd backend
python app.py
```
Runs at http://127.0.0.1:5000

## Frontend
Needs Node.js. Start the backend first.
```
cd frontend
npm install
npm run dev
```
Opens at http://localhost:5173

## Test
```
cd backend
python -m pytest
```
