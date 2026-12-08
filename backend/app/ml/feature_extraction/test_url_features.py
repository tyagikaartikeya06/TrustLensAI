
import unittest

from url_features import URLFeatureExtractor


class TestURLFeatureExtractor(unittest.TestCase):

    def setUp(self):
        self.extractor = URLFeatureExtractor()

    def test_https_url(self):
        features = self.extractor.extract_features(
            "https://www.google.com"
        )

        self.assertEqual(features["IsHTTPS"], 1)
        self.assertEqual(features["DomainLength"], 14)
        self.assertEqual(features["TLD"], "com")

    def test_http_url(self):
        features = self.extractor.extract_features(
            "http://example.com"
        )

        self.assertEqual(features["IsHTTPS"], 0)

    def test_ip_address(self):
        features = self.extractor.extract_features(
            "http://192.168.1.1/login"
        )

        self.assertEqual(features["IsDomainIP"], 1)
        self.assertEqual(features["TLD"], "")
        self.assertEqual(features["NoOfSubDomain"], 0)

    def test_query_parameters(self):
        features = self.extractor.extract_features(
            "https://example.com/login?user=test&id=123"
        )

        self.assertEqual(features["NoOfQMarkInURL"], 1)
        self.assertEqual(features["NoOfEqualsInURL"], 2)
        self.assertEqual(features["NoOfAmpersandInURL"], 1)

    def test_obfuscation(self):
        features = self.extractor.extract_features(
            "https://example.com/%2Flogin"
        )

        self.assertEqual(features["HasObfuscation"], 1)
        self.assertEqual(features["NoOfObfuscatedChar"], 1)

    def test_empty_url(self):
        with self.assertRaises(ValueError):
            self.extractor.extract_features("")

    def test_invalid_url(self):
        with self.assertRaises(ValueError):
            self.extractor.extract_features("https:///")

    def test_url_without_scheme(self):
        features = self.extractor.extract_features(
            "example.com/login"
        )

        self.assertEqual(features["IsHTTPS"], 0)
        self.assertEqual(features["DomainLength"], 11)

    def test_ratio_consistency(self):
        url = "https://example.com/login"
        features = self.extractor.extract_features(url)

        self.assertAlmostEqual(
            features["LetterRatioInURL"],
            features["NoOfLettersInURL"] / len(url)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
