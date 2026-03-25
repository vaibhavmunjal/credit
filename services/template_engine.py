import re

def fill_template(template, values):
    def replace(match):
        key = match.group(1)
        return str(values.get(key, f"[{key}]"))
    return re.sub(r"\{\{(.*?)\}\}", replace, template)