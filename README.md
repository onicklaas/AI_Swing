# Golf Swing AI Analyzer

Ett litet Python-verktyg som analyserar en golfsving från video. Det använder
[MediaPipe Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker)
för att spåra kroppens ledpunkter och räknar ut **ryggradsvinkeln** (vinkeln mellan
rygg och en lodrät linje) bild för bild. Resultatet ritas ut live ovanpå videon.

## Vad det gör

- Läser en videofil med OpenCV.
- Kör pose-detektion på varje bildruta.
- Tar mittpunkten mellan axlarna (landmark 11 & 12) och mittpunkten mellan
  höfterna (landmark 23 & 24).
- Ritar ryggraden som ett gult streck och skriver ut ryggvinkeln i grader,
  där ~180° motsvarar en spikrak upprätt rygg.

## Krav

- Python 3.11+ (utvecklat med 3.14)
- Paket:
  - `mediapipe`
  - `opencv-python`

Installera i en virtuell miljö:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

pip install mediapipe opencv-python
```

## Användning

1. Lägg din videofil i mappen `videos/` (t.ex. `videos/golfswing1.mp4`).
2. Ändra `video_path` i [swing_ai.py](swing_ai.py) till rätt fil.
3. Kör:

```bash
python swing_ai.py
```

Ett fönster öppnas och spelar upp videon med ryggvinkeln pålagd. Tryck **`q`**
för att avsluta.

AI-modellen (`pose_landmarker.task`, ~9 MB) laddas ner automatiskt första gången
om den inte redan finns i projektmappen.

## Filer

| Fil | Beskrivning |
| --- | --- |
| `swing_ai.py` | Huvudskriptet: videoinläsning, pose-detektion och vinkelberäkning. |
| `pose_landmarker.task` | MediaPipe-modellen (hämtas automatiskt vid behov). |
| `videos/` | Egna videoklipp (ignoreras av git). |

## Noteringar

- Bildrutorna skalas ner till 50 % (`skala = 0.5`) för snabbare bearbetning.
- Endast ledpunkter med `visibility > 0.5` används.
- `videos/` och `.venv/` är med i `.gitignore`.
