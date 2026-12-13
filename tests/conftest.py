import os
import hashlib

TEST_API_KEY = "tt_test_key_for_pytest"
os.environ["API_KEY_HASH"] = hashlib.sha256(TEST_API_KEY.encode()).hexdigest()
os.environ["POSTGRES_USER"] = "test"
os.environ["POSTGRES_PASSWORD"] = "test"
os.environ["POSTGRES_DB"] = "test"