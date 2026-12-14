import json
import sys

event = json.load(sys.stdin)
file_path = event.get("tool_input", {}).get("file_path")
if not file_path or not file_path.endswith(".py"):
    sys.exit(0)
print(json.dumps({"systemMessage": f"Змінений Python-файл: {file_path}"}, ensure_ascii=False))
