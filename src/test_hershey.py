from HersheyFonts import HersheyFonts

hf = HersheyFonts()
hf.load_default_font()

for char in [':', ')', 'U']:
    print(f"\nCharacter: {char}")
    for (x1, y1), (x2, y2) in hf.lines_for_text(char):
        print(f"  Line: ({x1}, {y1}) → ({x2}, {y2})")