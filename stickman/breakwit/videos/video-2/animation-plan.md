# Animation plan

One camera, no visible cuts, 54.7 seconds, 1080x1920, 30 frames a second. The camera path is in `code/film/path.py`, the acting in `code/film/film.py`.

People: `images/1-characters.png`. Places: `images/2-environment.jpg`. The 14 key shots: `images/3-shots-1-to-6.jpg`, `images/4-shots-7-to-14.jpg`, and each one alone in `images/shots/`. These pictures are older than the fixes below, so the gate, the fence and the kiss look different in the newest code.

| Seconds | Part | What happens | How it leads on |
| --- | --- | --- | --- |
| 0.0 to 4.6 | A | Sable walks out of the prison, straight towards us, and stops | same shot |
| 6.2 to 10.5 | A | His wife crosses behind him and walks in through the open gate. He sees her | same shot |
| 10.5 to 13.0 | A | Slow push onto his face | into the black of his eye |
| 13.0 to 17.0 | B | 14 years ago: his wife by the car, the lights flicker, she is gone | lights go out |
| 17.3 to 20.7 | B | Police lights, tape, blood on the car and the road | under the car, dark |
| 20.8 to 23.0 | C | A torch finds the knife under the bed | dark bed boards |
| 23.1 to 27.7 | D | Sable on the bunk, hands on his legs. The camera backs out between two bars | dark pillar passes |
| 27.8 to 32.1 | F | The gate is shut now. He walks to the fence, climbs it, goes over | dark pillar passes |
| 32.2 to 36.4 | E | Visiting room: she sits down, he comes in through the door behind her | same shot |
| 36.4 to 39.0 | E | Side view of the glass: she leans in and kisses it | same shot |
| 39.1 to 42.4 | E | She holds up the photo of their girl | same shot |
| 42.5 to 51.9 | E | Sable walks to the desk and asks. The guard looks at the screen: "He killed his wife." | same shot |
| 51.9 to 53.9 | E | Turn to Sable's face, his wife behind him | cut to black |

## What the owner did not like in version 1

| Said | Now in the code |
| --- | --- |
| He can't walk straight, his legs are bent | `film/gait.py`: both legs stay straight, he faces the way he walks |
| His wife doesn't go into the prison | She walks in through the open gate |
| Why does he go to the side of the prison | The gate is shut when he follows, so he climbs the fence next to it |
| Body and fence mix when he climbs | He is in front of the wire until he is over the top |
| Hands in the cell look wrong | Flat on his legs |
| Too much motion blur | Removed everywhere, and the camera turns less in the visiting room |
| Kiss: lips move without the face, body blends with the wall | Her whole upper body leans in, lips touch the glass, hands above the counter, a soft shadow under her |

These fixes were checked on stills and a small film. The owner has not seen or approved them.

## Still open

- Full HD sets for parts A, E and F.
- The scarf has no real cloth movement.
- The wife looks small when she walks through the gate.
- Climbing: his grip is only roughly matched to the wire.
