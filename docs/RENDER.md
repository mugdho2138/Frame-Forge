# The final render

`python studio.py render my_film` draws the final film: 1080 x 1920 or 1920 x 1080, 30 pictures a second. Stop it whenever you like; the same command goes on where it stopped, and after a change draws only the changed pieces.

A cinema film needs a graphics card for this. Everything before it does not. The time on a rented card has not been measured yet, so begin with a few seconds: `--from 0 --to 4`.

## Free: Kaggle

Kaggle lends two graphics cards for some hours every week. An account with a confirmed phone number is needed; only the person can do that.

1. Zip the folder of the film from `my_films`, without `work`.
2. kaggle.com, **Create > New Notebook**. Settings: Accelerator **GPU T4 x2**, Internet on. Leave the notebook private.
3. **Upload > New dataset**: the zip. Keep it private.
4. One cell:

```
!git clone -q --depth 1 https://github.com/mugdho2138/Frame-Forge /kaggle/temp/ff
!mkdir -p /kaggle/temp/ff/my_films && cp -r $(dirname $(find /kaggle/input -name film.py | head -1)) /kaggle/temp/ff/my_films/my_film
!cd /kaggle/temp/ff && bash stickman/cinema/kaggle.sh my_films/my_film film 1080x1920 30 --from 0 --to 4
```

5. Look at the four seconds. Then run the last line again without `--from 0 --to 4`.
6. `RENDERED` stands there only when size, length and sound are right. The film lies in Output.
7. Stop the session. It uses up hours while it runs.

The same script runs in any Linux workspace with an NVIDIA card. For `ink` films see [stickman/KAGGLE.md](../stickman/KAGGLE.md).

## Your own computer

With a graphics card: `python studio.py render my_film`. Without one: `--slow`. Count on minutes for every second of film, and ask the person first.
