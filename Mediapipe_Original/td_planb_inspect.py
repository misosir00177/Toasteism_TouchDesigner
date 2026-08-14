"""Read-only TouchDesigner network inspection for the Plan B prototype."""

import json


OUTPUT_PATH = r"D:\Projects\_S32Proj_Modulation\TouchDesigner\Mediapipe_Original\planb_network_inspect.json"


def safe_value(value):
    try:
        return value.eval() if hasattr(value, "eval") else value
    except Exception as exc:
        return "<error: {}>".format(exc)


def describe_operator(operator):
    info = {
        "path": operator.path,
        "name": operator.name,
        "type": operator.OPType,
        "family": operator.family,
        "valid": operator.valid,
    }

    try:
        info["inputs"] = [item.path for item in operator.inputs]
    except Exception:
        info["inputs"] = []

    if operator.family == "CHOP":
        try:
            info["channels"] = [channel.name for channel in operator.chans()]
        except Exception as exc:
            info["channels_error"] = str(exc)

    if operator.family == "DAT":
        try:
            info["text"] = operator.text[:50000]
        except Exception:
            pass

    if operator.isCOMP:
        try:
            info["custom_parameters"] = {
                parameter.name: safe_value(parameter)
                for page in operator.customPages
                for parameter in page.pars
            }
        except Exception as exc:
            info["custom_parameters_error"] = str(exc)

    return info


operators = root.findChildren(maxDepth=8)
relevant = []
for operator in operators:
    path_lower = operator.path.lower()
    name_lower = operator.name.lower()
    if (
        "face" in path_lower
        or "blend" in path_lower
        or "landmark" in path_lower
        or "mouth" in path_lower
        or "jaw" in path_lower
        or name_lower.startswith("out")
    ):
        relevant.append(describe_operator(operator))

payload = {
    "project": project.name,
    "project_folder": project.folder,
    "root_children": [describe_operator(item) for item in root.children],
    "relevant_operators": relevant,
}

with open(OUTPUT_PATH, "w", encoding="utf-8") as output_file:
    json.dump(payload, output_file, ensure_ascii=False, indent=2, default=str)

print("PLAN_B_INSPECT_COMPLETE", OUTPUT_PATH)
