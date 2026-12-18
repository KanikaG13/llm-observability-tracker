import pandas as pd
from datetime import datetime, timedelta
import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

models = [
    "gpt-4",
    "gpt-4o",
    "claude-3",
    "gemini-2"
]

features = [
    "chatbot",
    "summarizer",
    "translator",
    "code_assistant"
]

rows = []

for i in range(10000):

    timestamp = (
        datetime.now()
        - timedelta(
            minutes=random.randint(0, 10000)
        )
    )

    row = {

        "call_id": i + 1,

        "user_id":
        random.randint(1000, 2000),

        "feature":
        random.choice(features),

        "model":
        random.choice(models),

        "tokens_in":
        random.randint(50, 5000),

        "tokens_out":
        random.randint(50, 5000),

        "latency":
        round(random.uniform(0.5, 8.0), 2),

        "timestamp":
        timestamp
    }

    rows.append(row)

df = pd.DataFrame(rows)

output_file = BASE_DIR / "data" / "bronze" / "llm_logs.jsonl"

df.to_json(
    output_file,
    orient="records",
    lines=True
)

print("Logs generated successfully")