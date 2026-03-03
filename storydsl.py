import os
import sys


class StoryError(Exception):
    pass


class StoryInputFileError(Exception):
    pass


def parse_value(text):
    t = text.strip()
    if t.startswith('"') and t.endswith('"') and len(t) >= 2:
        return t[1:-1]
    if t == "true":
        return True
    if t == "false":
        return False
    if t.lstrip("-").isdigit():
        return int(t)
    return t


def parse_condition(text):
    parts = text.strip().split()
    if len(parts) < 3:
        raise StoryError()
    var_name = parts[0]
    op = parts[1]
    value = parse_value(" ".join(parts[2:]))
    if op not in ("==", "!=", ">", "<", ">=", "<="):
        raise StoryError()
    return {"var": var_name, "op": op, "value": value}


def parse_story(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except Exception:
        raise StoryInputFileError()

    scenes = {}
    current_scene = None
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if line == "" or line.startswith("#"):
            i += 1
            continue

        if line.startswith("scene "):
            scene_name = line[6:].strip()
            if scene_name == "":
                raise StoryError()
            if scene_name in scenes:
                raise StoryError()
            current_scene = scene_name
            scenes[current_scene] = []
            i += 1
            continue

        if current_scene is None:
            raise StoryError()

        if line.startswith("say "):
            text = line[4:].strip()
            if text.startswith('"') and text.endswith('"') and len(text) >= 2:
                text = text[1:-1]
            scenes[current_scene].append(("say", text))
            i += 1
            continue

        if line.startswith("set ") or line.startswith("give "):
            if line.startswith("set "):
                rest = line[4:].strip()
            else:
                rest = line[5:].strip()
            if "=" not in rest:
                raise StoryError()
            var_name, raw_value = rest.split("=", 1)
            var_name = var_name.strip()
            if var_name == "":
                raise StoryError()
            scenes[current_scene].append(("set", var_name, parse_value(raw_value)))
            i += 1
            continue

        if line.startswith("character "):
            name = line[10:].strip()
            if name == "":
                raise StoryError()
            if name.startswith('"') and name.endswith('"') and len(name) >= 2:
                name = name[1:-1]
            scenes[current_scene].append(("character", name))
            i += 1
            continue

        if line.startswith("if "):
            rest = line[3:].strip()
            if "->" not in rest:
                raise StoryError()
            cond_text, target = rest.split("->", 1)
            target = target.strip()
            if target == "":
                raise StoryError()
            cond = parse_condition(cond_text)
            scenes[current_scene].append(("if", cond, target))
            i += 1
            continue

        if line in ("choice", "choice [", "choice["):
            options = []
            i += 1
            while i < len(lines):
                option_line = lines[i].strip()

                if option_line == "]":
                    i += 1
                    break

                if option_line == "" or option_line.startswith("#"):
                    if len(options) > 0:
                        break
                    i += 1
                    continue

                if (
                    option_line.startswith("scene ")
                    or option_line.startswith("say ")
                    or option_line.startswith("give ")
                    or option_line.startswith("set ")
                    or option_line.startswith("if ")
                    or option_line.startswith("character ")
                    or option_line.startswith("choice")
                ):
                    break

                if "->" not in option_line:
                    raise StoryError()

                option_text, right = option_line.split("->", 1)
                option_text = option_text.strip()
                if option_text.startswith('"') and option_text.endswith('"') and len(option_text) >= 2:
                    option_text = option_text[1:-1]
                right = right.strip()
                if option_text == "" or right == "":
                    raise StoryError()

                cond = None
                target = right
                if " if " in right:
                    target, cond_text = right.split(" if ", 1)
                    target = target.strip()
                    cond = parse_condition(cond_text.strip())
                if target == "":
                    raise StoryError()

                options.append((option_text, target, cond))
                i += 1

            if len(options) == 0:
                raise StoryError()
            for opt in options:
                scenes[current_scene].append(("choice", opt[0], opt[1], opt[2]))
            continue

        if "->" in line:
            option_text, target = line.split("->", 1)
            option_text = option_text.strip()
            target = target.strip()
            if option_text == "" or target == "":
                raise StoryError()
            if option_text.startswith('"') and option_text.endswith('"') and len(option_text) >= 2:
                option_text = option_text[1:-1]
            scenes[current_scene].append(("choice", option_text, target, None))
            i += 1
            continue

        raise StoryError()

    if len(scenes) == 0:
        scenes["start"] = []

    if "start" not in scenes:
        raise StoryError()

    for scene_name, commands in scenes.items():
        for cmd in commands:
            if cmd[0] == "if":
                if cmd[2] not in scenes:
                    raise StoryError("ErrorScene")
            if cmd[0] == "choice":
                if cmd[2] not in scenes:
                    raise StoryError()

    return scenes


def ask_for_choice(options):
    while True:
        try:
            raw = input("Выбор: ").strip()
        except EOFError:
            return 0
        if not raw.isdigit():
            print("Введите номер.")
            continue
        idx = int(raw) - 1
        if idx < 0 or idx >= len(options):
            print("Нет такого.")
            continue
        return idx


def check_condition(cond, state):
    left = state.get(cond["var"], 0)
    right = cond["value"]
    op = cond["op"]
    if op == "==":
        return left == right
    if op == "!=":
        return left != right
    if op == ">":
        return left > right
    if op == "<":
        return left < right
    if op == ">=":
        return left >= right
    if op == "<=":
        return left <= right
    return False


def run_story(scenes, start_scene="start"):
    state = {}
    current_scene = start_scene

    while True:
        commands = scenes.get(current_scene)
        if commands is None:
            return

        jumped = False
        i = 0

        while i < len(commands):
            cmd = commands[i]

            if cmd[0] == "say":
                speaker = state.get("_character")
                if speaker:
                    print(f"{speaker}: {cmd[1]}")
                else:
                    print(cmd[1])
                i += 1
                continue

            if cmd[0] == "set":
                state[cmd[1]] = cmd[2]
                i += 1
                continue

            if cmd[0] == "character":
                state["_character"] = cmd[1]
                i += 1
                continue

            if cmd[0] == "if":
                if check_condition(cmd[1], state):
                    current_scene = cmd[2]
                    jumped = True
                    break
                i += 1
                continue

            if cmd[0] == "choice":
                options = []
                while i < len(commands) and commands[i][0] == "choice":
                    ch = commands[i]
                    if ch[3] is None or check_condition(ch[3], state):
                        options.append((ch[1], ch[2]))
                    i += 1

                if len(options) == 0:
                    continue

                for n, item in enumerate(options, start=1):
                    print(f"{n}. {item[0]}")
                picked = ask_for_choice(options)
                current_scene = options[picked][1]
                jumped = True
                break

            i += 1

        if not jumped:
            break


def get_story_file_from_argv(argv):
    if len(argv) != 2:
        raise StoryInputFileError()
    filename = argv[1]
    if not os.path.isfile(filename):
        raise StoryInputFileError()
    return filename


def main():
    try:
        story_file = get_story_file_from_argv(sys.argv)
        scenes = parse_story(story_file)
        run_story(scenes)
    except StoryInputFileError:
        print("Ошибка файла.")
        raise SystemExit(1)
    except StoryError:
        if Exception == "ErrorScene":
            print("Erorr in line XX")
        else:
            print("Ошибка сценария")
            raise SystemExit(1)


if __name__ == "__main__":
    main()
