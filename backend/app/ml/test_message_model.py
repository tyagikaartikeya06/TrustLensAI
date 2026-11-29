from pathlib import Path
import joblib

MODEL_PATH = (
    Path(__file__).resolve().parent
    / "models"
    / "message_classifier.joblib"
)

model = joblib.load(MODEL_PATH)

test_messages = [
    "Congratulations! You have won a lottery. Pay a fee to claim it.",
    "Hey, are we meeting at college tomorrow?",
    "Your bank account will be suspended. Share your OTP.",
    "Your electricity bill payment was successful."
]

print("\n========== TRUSTLENS AI ML PREDICTIONS ==========")

for message in test_messages:
    prediction = model.predict([message])[0]
    probabilities = model.predict_proba([message])[0]

    confidence = max(probabilities) * 100

    print("\nMessage:", message)
    print("Predicted class:", prediction)
    print("Model confidence:", round(confidence, 2), "%")
