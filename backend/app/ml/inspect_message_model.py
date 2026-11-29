from pathlib import Path
import joblib

model_path = (
    Path(__file__).resolve().parent
    / "models"
    / "message_classifier.joblib"
)

model = joblib.load(model_path)

vectorizer = model.named_steps["tfidf"]
classifier = model.named_steps["classifier"]

feature_names = vectorizer.get_feature_names_out()
coefficients = classifier.coef_[0]

top_scam = coefficients.argsort()[-15:][::-1]
top_legitimate = coefficients.argsort()[:15]

print("\n========== WORDS ASSOCIATED WITH SCAM ==========")
for index in top_scam:
    print(feature_names[index], round(coefficients[index], 4))

print("\n========== WORDS ASSOCIATED WITH LEGITIMATE ==========")
for index in top_legitimate:
    print(feature_names[index], round(coefficients[index], 4))
