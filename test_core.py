import unittest
from core import parse_env, infer_type, compare_envs, TYPE_INT, TYPE_BOOL, TYPE_FLOAT, TYPE_JSON, TYPE_STRING, TYPE_EMPTY


class TestEnvDrift(unittest.TestCase):

    def test_parse_env_basic(self):
        raw = """
        PORT=8080
        HOST=localhost
        # Comment line
        DEBUG=true
        """
        parsed = parse_env(raw)
        self.assertEqual(parsed, {"PORT": "8080", "HOST": "localhost", "DEBUG": "true"})

    def test_parse_env_quotes_and_exports(self):
        raw = """
        export DB_NAME="production_db"
        API_KEY='secret_key_123'
        INLINE_COMMENT=val # this is comment
        EMPTY_KEY=
        """
        parsed = parse_env(raw)
        self.assertEqual(parsed["DB_NAME"], "production_db")
        self.assertEqual(parsed["API_KEY"], "secret_key_123")
        self.assertEqual(parsed["INLINE_COMMENT"], "val")
        self.assertEqual(parsed["EMPTY_KEY"], "")

    def test_infer_type(self):
        self.assertEqual(infer_type(""), TYPE_EMPTY)
        self.assertEqual(infer_type("123"), TYPE_INT)
        self.assertEqual(infer_type("12.34"), TYPE_FLOAT)
        self.assertEqual(infer_type("true"), TYPE_BOOL)
        self.assertEqual(infer_type("false"), TYPE_BOOL)
        self.assertEqual(infer_type("{\"key\": 1}"), TYPE_JSON)
        self.assertEqual(infer_type("hello_world"), TYPE_STRING)

    def test_compare_envs_missing_and_extra(self):
        base = {"PORT": "3000", "SECRET": "xyz", "CACHE": "redis"}
        target = {"PORT": "3000", "NEW_FEATURE": "on"}

        res = compare_envs(base, target)
        self.assertTrue(res["has_drift"])
        self.assertEqual(res["missing"], ["CACHE", "SECRET"])
        self.assertEqual(res["extra"], ["NEW_FEATURE"])

    def test_compare_envs_type_mismatch(self):
        base = {"PORT": "8080", "STATUS": "true"}
        target = {"PORT": "eight-thousand", "STATUS": "true"}

        res = compare_envs(base, target, check_types=True)
        self.assertTrue(res["has_drift"])
        self.assertIn("PORT", res["type_mismatches"])
        self.assertEqual(res["type_mismatches"]["PORT"]["base_type"], TYPE_INT)
        self.assertEqual(res["type_mismatches"]["PORT"]["target_type"], TYPE_STRING)

    def test_compare_envs_empty_check(self):
        base = {"API_URL": "https://api.example.com"}
        target = {"API_URL": ""}

        res = compare_envs(base, target, check_empty=True)
        self.assertTrue(res["has_drift"])
        self.assertEqual(res["empty"], ["API_URL"])

    def test_compare_envs_identical(self):
        base = {"A": "1", "B": "prod"}
        target = {"A": "2", "B": "dev"}

        res = compare_envs(base, target, check_types=True, check_empty=True)
        self.assertFalse(res["has_drift"])
        self.assertEqual(res["missing"], [])
        self.assertEqual(res["extra"], [])
        self.assertEqual(res["type_mismatches"], {})
        self.assertEqual(res["empty"], [])


if __name__ == "__main__":
    unittest.main()
