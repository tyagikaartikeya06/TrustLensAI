
import re
import ipaddress
from urllib.parse import urlsplit


class URLFeatureExtractor:
    """
    Extract reproducible URL-only features for TrustLensAI.

    All character counts and ratios are calculated from the
    trimmed URL string supplied by the user.

    These are our own documented feature definitions.
    They are not claimed to reproduce PhiUSIIL's formulas.
    """

    SPECIAL_CHARS = [
        "@", "-", "_", ".", "/", "#", "%", "+"
    ]

    def extract_features(self, url: str) -> dict:

        if not isinstance(url, str) or not url.strip():
            raise ValueError("A valid URL string is required.")

        url = url.strip()

        # Prepare URL for parsing without changing the
        # original representation used for character counts.
        parse_url = url if "://" in url else "http://" + url

        try:
            parsed = urlsplit(parse_url)
            domain = parsed.hostname or ""
        except ValueError as exc:
            raise ValueError("Invalid URL format.") from exc

        if not domain:
            raise ValueError("Unable to extract domain from URL.")

        # Basic URL features
        url_length = len(url)
        domain_length = len(domain)

        is_https = int(parsed.scheme.lower() == "https")

        # IP address detection
        try:
            ipaddress.ip_address(domain)
            is_domain_ip = 1
        except ValueError:
            is_domain_ip = 0

        # TLD and subdomain heuristic
        if is_domain_ip:
            tld = ""
            no_of_subdomain = 0
        else:
            domain_parts = domain.rstrip(".").split(".")

            tld = (
                domain_parts[-1]
                if len(domain_parts) > 1
                else ""
            )

            no_of_subdomain = max(len(domain_parts) - 2, 0)

        tld_length = len(tld)

        # Character analysis on the original trimmed URL
        letters = sum(c.isalpha() for c in url)
        digits = sum(c.isdigit() for c in url)

        all_special_chars = sum(
            not c.isalnum() for c in url
        )

        other_special_chars = sum(
            url.count(char) for char in self.SPECIAL_CHARS
        )

        # Percent-encoded character detection
        obfuscated_chars = len(
            re.findall(r"%[0-9a-fA-F]{2}", url)
        )

        has_obfuscation = int(obfuscated_chars > 0)

        # Query structure
        equals_count = url.count("=")
        question_count = url.count("?")
        ampersand_count = url.count("&")

        safe_length = max(url_length, 1)

        return {
            "URLLength": url_length,
            "DomainLength": domain_length,
            "IsDomainIP": is_domain_ip,
            "TLD": tld,
            "TLDLength": tld_length,
            "NoOfSubDomain": no_of_subdomain,
            "HasObfuscation": has_obfuscation,
            "NoOfObfuscatedChar": obfuscated_chars,
            "ObfuscationRatio": obfuscated_chars / safe_length,
            "NoOfLettersInURL": letters,
            "LetterRatioInURL": letters / safe_length,
            "NoOfDegitsInURL": digits,
            "DegitRatioInURL": digits / safe_length,
            "NoOfEqualsInURL": equals_count,
            "NoOfQMarkInURL": question_count,
            "NoOfAmpersandInURL": ampersand_count,
            "NoOfOtherSpecialCharsInURL": other_special_chars,
            "SpacialCharRatioInURL": all_special_chars / safe_length,
            "IsHTTPS": is_https
        }
