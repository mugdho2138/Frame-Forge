# Make your own characters

Characters are plain text. Open `characters/examples.json`, copy a block, change it and save. You can also add your own `.json` file to that folder; every file there is read.

```json
{
  "mia": {"skin": "e8b98c", "hair": "5a2d1a", "style": "bun", "wear": "tee", "top": "d8352a"},
  "grandpa": {"like": "chacha", "top": "8fb4d8"}
}
```

See the result: `python -m stickman sheet --only mia,grandpa --output sheet.png`. Use the name in a film: `s.person("mia", ...)`.

| Entry | Values |
| --- | --- |
| `like` | Start from an existing character and change only what you list |
| `skin`, `hair`, `beard_color`, `hat_color` | Colour, such as `f4b183` |
| `style` | short, bald, spiky, messy, curly, bun, long, pony, braid, none |
| `wear` | tee, shirt, layers (open shirt over a tee), hoodie, jersey, suit, pyjama, police, panjabi (long tunic), kameez (tunic with a scarf), saree, genji (vest) |
| `top` | Colour of the clothes |
| `trim` | Second colour: tie, checks, hoodie cords, border |
| `shoes` | Colour, or empty for plain ink feet |
| `low` | none, or lungi (wrapped skirt) with `low_color` and `low_line` |
| `scarf` | Colour, or empty for none |
| `hat` | empty, cap, police, tupi |
| `beard` | empty, moustache, full, stubble |
| `lashes` | `true` draws a woman: lashes, fine brows and a waist |
| `lips` | Lipstick colour, or empty |
| `streak` | Lighter strands in long, pony or braided hair |
| `glasses` | empty, round, dark |
| `belly` | 0.9 slim, 1 normal, 1.45 big |
| `size` | 0.7 for a child, 1 for a grown person |
| `extra` | List of your own drawings, see below |

A typing mistake is reported by name, together with the values you can use.

## Draw something new

`extras.py` holds drawings a character can wear. Each is a small cairo function:

```python
@stick.extra("halo")
def halo(p, L, P):
    p.oval(0, 0.42, 0.20, 0.05)
    p.ink(0.03, "f2c230")
```

Add `"extra": ["halo"]` to the character. The middle of the head is (0, 0), its radius about 0.30 and up is positive. Use `@stick.extra("belt", on="body")` for the body, where (0, 0) is the hips. `p.oval`, `p.curve`, `p.soft` (shaded fill) and `p.ink` (outline) match the look of the rest, and `p.k` is the cairo context for everything else.

Design your own people. Do not copy characters that belong to someone else.
