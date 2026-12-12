# Event Ticket Booking System

## Run the backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m unittest -v
export JWT_SECRET="use-a-long-random-value-of-32-chars-or-more" ADMIN_CODE="choose-a-code"
uvicorn --factory app.main:create_app --reload
```
API documentation is served at http://127.0.0.1:8000/docs
