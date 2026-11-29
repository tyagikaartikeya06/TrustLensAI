from app.services.ollama_service import generate_explanation

result = generate_explanation(
    "Explain three warning signs of a phishing SMS."
)

print("\nTRUSTLENS AI RESPONSE:\n")
print(result)