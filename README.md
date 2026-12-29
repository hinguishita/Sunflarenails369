# Sunflare Nails by Mahek

## Run on your computer
1. `python -m venv venv`
2. Windows: `venv\Scripts\activate`   Mac/Linux: `source venv/bin/activate`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill it in.
5. `uvicorn app.main:app --reload`, then open http://127.0.0.1:8000

Pages open without any keys. Booking needs Google Calendar; WhatsApp needs Meta.

## Google Calendar
1. In Google Cloud, enable the Calendar API and create a service account with a JSON key.
2. Save the key here as `credentials.json`.
3. Share the owner's calendar with the service account email ("Make changes to events").
4. Put the Calendar ID (often the Gmail address) in `.env`. Do not use `primary`.

## WhatsApp
1. Create a Meta app with the WhatsApp use case; put the token, phone number ID and app secret in `.env`.
2. Run `ngrok http 8000` and set the webhook to `https://YOUR-ADDRESS/webhook/whatsapp`.
3. Subscribe to the `messages` field.
4. Create a Utility template `booking_confirmed` (language `en`):
   `Hi {{1}}, your {{2}} is booked for {{3}} at {{4}}. See you soon!`

## Before launch
Check prices, set the real WhatsApp number, add spam protection to the booking form,
and use hosting that stays awake with a permanent database. Never upload `.env` or `credentials.json`.
