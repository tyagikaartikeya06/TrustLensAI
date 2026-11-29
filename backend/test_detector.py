
from app.services.message_detector import analyze_message


test_messages = [
    "URGENT! Share your OTP immediately to claim your prize!",
    "Please send OTP to verify your account.",
    "Congratulations! You are a lucky winner.",
    "Your payment is required. Pay now.",
    "Hello! How are you doing today?"
]


for message in test_messages:

    print("\n----------------------------------")
    print("MESSAGE:", message)

    result = analyze_message(message)

    print("INDICATORS:", result["indicators"])
    print("TOTAL:", result["total_indicators"])
