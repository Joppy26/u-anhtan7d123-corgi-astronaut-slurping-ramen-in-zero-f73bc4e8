# Corgi Astronaut Slurping Ramen in Zero Gravity

A deterministic PIL illustration for the make.fun competition of the same name:
a cheerful corgi in a tiny astronaut spacesuit and glass helmet floats beside
a round cabin window overlooking Earth, slurping instant ramen with chopsticks
while noodles, broth droplets, a pea, a shrimp and a chili drift away in
zero gravity.

## Run

```sh
python3 -P -s main.py
```

Writes `entry.png` (1024x1024) next to `main.py`, or `/output/entry.png`
when the grader's `/output` directory exists. Requires Pillow; no network,
no randomness beyond fixed seeds, so every run produces the same image.
