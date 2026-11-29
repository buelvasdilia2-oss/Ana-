import sys
L = {
 1: ["Good morning! I'm Baby Burbu.", "And this is Pío, my friend.", "Let's sing!"],
 2: ["Time to brush our teeth!", "Just a little toothpaste.", "Up and down."],
 3: ["Side to side.", "Bye-bye, sugar bugs!", "Water, and... all done!"],
 4: ["Let's play in the garden!", "Sand over here, sand over there.", "Oops! Dirty little hands."],
 5: ["Water and soap.", "Rub, rub, rub.", "Between the little fingers."],
 6: ["Rinse, rinse.", "Dry with the towel.", "Clean little hands!"],
 7: ["Time to eat!", "Banana and apple.", "Yummy and healthy!"],
 8: ["What a lovely day!", "Now it's time to rest.", "Bye-bye, friends!"],
}
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1344", "PlayResY: 768", "WrapStyle: 0", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Kids,DejaVu Sans,46,&H00FFFFFF,&H00FFFFFF,&H00703010,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,42,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for sc, lines in L.items():
    base = 5 + 15 * (sc - 1)
    for k, txt in enumerate(lines):
        a = base + 4 * k + 0.2; b = base + 4 * k + 3.8
        out.append(f"Dialogue: 0,{ts(a)},{ts(b)},Kids,,0,0,0,,{{\\fad(150,150)}}{txt}")
open(sys.argv[1], 'w', encoding='utf-8').write("\n".join(out) + "\n")
