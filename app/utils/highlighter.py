import code
from jinja2 import pass_context
import re

@pass_context
def highlight_functions(ctx, code, called_functions=None, defined_functions=None):
    function_colors = ctx.get("function_colors", {})
    all_funcs = set()
    print("🔍 Highlighting called:", called_functions, "| defined:", defined_functions)
    print("🎨 Function colors from context:", ctx.get('function_colors'))

    if defined_functions:
        all_funcs.update(defined_functions)
    if called_functions:
        all_funcs.update(called_functions)

    applied = set()

    for func in sorted(all_funcs, key=len, reverse=True):
        if func in applied:
            continue

        color = function_colors.get(func, "#00bfff")

        classes = []
        if defined_functions and func in defined_functions:
            classes.append("function-def")
        if called_functions and func in called_functions:
            classes.append("function-call")
        if not classes:
            continue

        class_attr = " ".join(classes)
        pattern = r'\b' + re.escape(func) + r'\b'

        print(f"🧪 Trying to match: {func} with pattern {pattern}")
        repl = f'<span class="{class_attr}" style="color:{color}">{func}</span>'
        new_code, count = re.subn(pattern, repl, code)
        if count:
            print(f"✅ Replaced: {func}")
        code = new_code
        applied.add(func)

    # ✅ Wrap 'import' and 'from' lines
    wrapped_lines = []
    for line in code.splitlines():
        stripped = line.strip()
        if stripped.startswith("import ") or stripped.startswith("from "):
            wrapped_lines.append(f'<span class="import-line">{line}</span>')
        else:
            wrapped_lines.append(line)

    print("🔚 Final highlighted code preview:\n", "\n".join(wrapped_lines[:10]))  # preview first 10 lines
    return "\n".join(wrapped_lines)
