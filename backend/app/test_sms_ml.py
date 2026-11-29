from app.services.sms_ml_detector import analyze_sms_ml

messages = [
    "Congratulations! You have won a free prize. Claim now!",
    "Hey, are we meeting for lunch today?"
]

for message in messages:
    print("\nMessage:", message)
    print("Analysis:", analyze_sms_ml(message))