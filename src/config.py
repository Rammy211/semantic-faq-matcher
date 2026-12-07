from pathlib import Path

# Project root = the folder that contains src/
BASE_DIR = Path(__file__).resolve().parent.parent

# Data files
TRAIN_PATH = BASE_DIR / "data" / "raw" / "banking_train.csv"
TEST_PATH = BASE_DIR / "data" / "raw" / "banking_test.csv"
FAQ_PATH = BASE_DIR / "data" / "faq" / "faqs.csv"

# Saved model outputs
ARTIFACTS_DIR = BASE_DIR / "artifacts"

# Model settings
MODEL_NAME = "all-MiniLM-L6-v2"
MAX_SEQ_LENGTH = 64
TOP_K = 3
RANDOM_SEED = 42
CONFIDENCE_THRESHOLD = 0.55  # below this, the app says "no confident match"
HIGH_CONFIDENCE = 0.80  # scores at or above this count as "high confidence"

if __name__ == "__main__":
    for name in ["TRAIN_PATH", "TEST_PATH", "FAQ_PATH", "ARTIFACTS_DIR"]:
        path = globals()[name]
        print(f"{name:14} exists={path.exists()}  {path}")