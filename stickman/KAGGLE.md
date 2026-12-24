# Full renders run on Kaggle

The owner decided this: **every full render of a stickman film runs on Kaggle's free graphics card, started by the assistant without being asked.** `check`, stills and `test` stay where the assistant works. The same frames and the same settings are rendered (1080 x 1920, 30 frames a second, hardware smoothing), so nothing is lost in quality.

Kaggle gives 30 hours a week. The owner is signed in at kaggle.com in his Brave browser, which the assistant reaches with Claude in Chrome. If he is not signed in, or Kaggle asks for a phone number or a code, only he can do that. Never ask for his password.

## Steps for the assistant

1. `check` says ready and the owner has approved the film. Kaggle is for the full film only.
2. Put `film.py`, the modules and the sound it needs into one folder and zip it. A browser upload takes 3.8 MB at a time: use the MP3 of the voice, not the WAV, and the finished sound as MP3 with 192 kbit/s.
3. Open <https://www.kaggle.com/code> and make a **New Notebook**. It is private; leave it so. Settings > Accelerator > **GPU T4 x2**, and Internet on.
4. **Upload > New dataset**: the zip. Datasets are private by default; check it before you confirm. Kaggle unpacks it.
5. Put this into the first cell with the right names, and run it with Ctrl + Enter:

   ```
   !git clone -q https://github.com/mugdho2138/Frame-Forge /kaggle/temp/ff; cd /kaggle/temp/ff && git pull -q && bash stickman/kaggle.sh film.py sound.mp3
   ```

6. Wait for `RENDERED`. The script stops by itself when no graphics card draws, a file is missing or the picture is too small. Look at `film-frames.jpg` in the output once.
7. The film lies in Output, `/kaggle/working`. Download it only with the owner's yes, then put it where he keeps his films.
8. **Stop the session** (the power button). It uses up his hours while it runs.

After notes from the owner, upload the changed file as a new version of the dataset, or change it in the running session, and run the same cell again. While a session lives, unchanged pieces are taken from the last render.

If Kaggle cannot be used (hours used up, not signed in, browser away), say so and ask before rendering slowly on a processor. Never lower the size, frame rate or effects to save time.

## Typing into a notebook

Click into a cell before typing; outside a cell letters are shortcuts. A command that reads input inside `%%bash` swallows the rest of the script: use `!` lines, or `</dev/null`.
