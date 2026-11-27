import json, sys
src, dst, name = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(src))
c = d.get("colors", {})
MAP = {
    "background": "editor.background",
    "foreground": "editor.foreground",
    "caret": "editorCursor.foreground",
    "selection": "editor.selectionBackground",
    "inactive_selection": "editor.inactiveSelectionBackground",
    "line_highlight": "editor.lineHighlightBackground",
    "gutter_foreground": "editorLineNumber.foreground",
    "gutter_foreground_highlight": "editorLineNumber.activeForeground",
    "guide": "editorIndentGuide.background1",
    "active_guide": "editorIndentGuide.activeBackground1",
    "invisibles": "editorWhitespace.foreground",
    "find_highlight": "editor.findMatchHighlightBackground",
    "brackets_foreground": "editorBracketMatch.border",
    "rulers": "editorRuler.foreground",
    "misspelling": "editorError.foreground",
    "line_diff_added": "editorGutter.addedBackground",
    "line_diff_modified": "editorGutter.modifiedBackground",
    "line_diff_deleted": "editorGutter.deletedBackground",
}
globals_ = {k: c[v] for k, v in MAP.items() if c.get(v)}
if "guide" not in globals_ and c.get("editorIndentGuide.background"):
    globals_["guide"] = c["editorIndentGuide.background"]
if "active_guide" not in globals_ and c.get("editorIndentGuide.activeBackground"):
    globals_["active_guide"] = c["editorIndentGuide.activeBackground"]
globals_["brackets_options"] = "underline"
globals_["selection_border_width"] = "0"

rules = []
for t in d.get("tokenColors", []):
    sc = t.get("scope")
    st = t.get("settings", {})
    if not sc:
        continue
    if isinstance(sc, list):
        sc = ", ".join(sc)
    r = {"scope": sc}
    if t.get("name"):
        r = {"name": t["name"], **r}
    if st.get("foreground"): r["foreground"] = st["foreground"]
    if st.get("background"): r["background"] = st["background"]
    fs = (st.get("fontStyle") or "").strip()
    if fs:
        fs = " ".join(x for x in fs.split() if x in ("bold", "italic", "underline")) or None
        if fs: r["font_style"] = fs
    if len(r) > (2 if "name" in r else 1):
        rules.append(r)

json.dump({"name": name, "author": "converted from VS Code theme", "globals": globals_, "rules": rules},
          open(dst, "w"), indent=4)
print(len(rules), "rules;", sorted(globals_))
