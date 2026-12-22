"""Validate the response against the supplied schema and check source references."""
import json,re
from pathlib import Path
from jsonschema import Draft202012Validator,FormatChecker
p=Path(__file__).resolve().parent
schema=json.loads((p/"inputs/review-response.schema.json").read_text())
response=json.loads((p/"response.json").read_text())
Draft202012Validator.check_schema(schema)
Draft202012Validator(schema,format_checker=FormatChecker()).validate(response)
ids={s["id"] for s in response["sources"]}
assert len(ids)==len(response["sources"])
assert all(set(v.get("prior_work",[]))<=ids for v in response["verdicts"])
assert [v["id"] for v in response["verdicts"]]==["R-020","R-021","R-022","R-023"]
assert (p/response["report"]).is_file()
print("Schema and source references valid")
