# Languages and fonts

English, Hindi and Bangla work as they are, also mixed in one line. Joined letters and vowel signs are shaped correctly on every system.

```sh
python -m stickman film stickman.films.hello --language hi --output hello-hi.mp4   # en, hi or bn
```

## Your captions

Write them in `WORDS` in your film. One film can hold several languages, as `films/hello.py` does.

## The street

Shop boards, packets, the tea stall and the bus follow `dhaka.lane(language="en")`. The words are in `words.py`. For another language copy a block there, translate it and add its key to `LANGUAGES`.

## Another script

Put a `.ttf` or `.otf` font that covers the script into `stickman/fonts`. It is found by itself; use a font whose licence allows it. If a letter has no font, the engine names the letter instead of drawing an empty box.

A line in one right-to-left script is shaped by the same library, but this has not been checked by a reader. Look closely at such lines, above all where they mix with English.

## Voice

Record or generate the voice first, note when each phrase starts, put those times in `WORDS`, then render with `--audio voice.mp3`.
