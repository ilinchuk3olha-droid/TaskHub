import os
import json
FILEPATH = "data/todos.txt"
def get_todos(filepath=FILEPATH):
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as file:
        content = file.read()
    if not content.strip():
        return []
    return json.loads(content)
def write_todos(todos_arg, filepath=FILEPATH):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(todos_arg, file, ensure_ascii=False, indent=4)
if __name__ == "__main__":
    print("TaskHub")
    print(get_todos())