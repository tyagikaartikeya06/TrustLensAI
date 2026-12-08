
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(
    BASE_DIR / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = df.drop_duplicates(subset="URL").copy()

# Features provisionally extractable from URL strings
url_features = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLD",
    "TLDLength",
    "NoOfSubDomain",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL",
    "IsHTTPS"
]

# Features requiring webpage analysis
web_features = [
    "LineOfCode",
    "LargestLineLength",
    "HasTitle",
    "Title",
    "DomainTitleMatchScore",
    "URLTitleMatchScore",
    "HasFavicon",
    "Robots",
    "IsResponsive",
    "NoOfURLRedirect",
    "NoOfSelfRedirect",
    "HasDescription",
    "NoOfPopup",
    "NoOfiFrame",
    "HasExternalFormSubmit",
    "HasSocialNet",
    "HasSubmitButton",
    "HasHiddenFields",
    "HasPasswordField",
    "Bank",
    "Pay",
    "Crypto",
    "HasCopyrightInfo",
    "NoOfImage",
    "NoOfCSS",
    "NoOfJS",
    "NoOfSelfRef",
    "NoOfEmptyRef",
    "NoOfExternalRef"
]

# Features requiring further methodology investigation
investigate_features = [
    "URLSimilarityIndex",
    "TLDLegitimateProb",
    "URLCharProb",
    "CharContinuationRate"
]

def inspect_features(name, features):
    available = [f for f in features if f in df.columns]
    missing = [f for f in features if f not in df.columns]

    print(f"\n{'=' * 50}")
    print(name)
    print("=" * 50)

    print("Available:", len(available))
    print("Missing:", missing)

    print("\nFeature names:")
    print(available)

inspect_features("URL-ONLY CANDIDATES", url_features)

inspect_features("WEBPAGE FEATURES", web_features)

inspect_features(
    "FEATURES REQUIRING INVESTIGATION",
    investigate_features
)

print("\nDATASET READY FOR FEATURE AUDIT")
print("Cleaned shape:", df.shape)
