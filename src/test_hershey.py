from HersheyFonts import HersheyFonts

hf = HersheyFonts()
hf.load_default_font()

for (x1, y1), (x2, y2) in hf.lines_for_text('+'):
    print(f"Line: ({x1}, {y1}) → ({x2}, {y2})")