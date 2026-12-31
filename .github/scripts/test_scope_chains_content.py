"""Check the scope chains tutorial links, session table and front matter."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DECK = os.path.join(ROOT, "_pages", "Activities", "liascript-scope-chains.md")
TUTORIAL = os.path.join(ROOT, "_pages", "Tutorials", "tutorial-scope-chains.md")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def test_deck_links_to_parent_tutorial():
    text = read(DECK)
    assert "Ursinus-CS374-Fall2026/Tutorials/ScopeChains" not in text
    assert "https://www.billmongan.com/Ursinus-CS374/Tutorials/ScopeChains" in text


def test_how_today_runs_table_has_no_blank_lines():
    lines = read(DECK).splitlines()
    start = lines.index("| Segment | What your team does |")
    rows = [lines[start]]
    for line in lines[start + 1:]:
        if line.startswith("|"):
            rows.append(line)
        else:
            break
    assert len(rows) == 7, "How Today Runs table is split by a blank line: %r" % rows


def test_tutorial_front_matter_has_no_blank_lines():
    text = read(TUTORIAL)
    assert text.startswith("---\n")
    end = text.index("\n---", 3)
    front = text[4:end]
    assert front.strip() != ""
    assert "\n\n" not in front


if __name__ == "__main__":
    test_deck_links_to_parent_tutorial()
    test_how_today_runs_table_has_no_blank_lines()
    test_tutorial_front_matter_has_no_blank_lines()
