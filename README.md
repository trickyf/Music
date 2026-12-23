# Booth Studio

A music app that runs in your browser. Open `index.html` and press a button to start the audio. There's no build step and nothing to install.

## What's in it

**Live code.** Write patterns in a small Strudel-style language and hear them loop. Edit while it plays and press `Ctrl+Enter` (`Cmd+Enter` on Mac). The new version starts at the next bar.

```js
setbpm(124)
$: s("bd*4, ~ cp ~ cp, [~ hh]*4")
$: note("<[~ a1]*4 [~ a1]*4 [~ f1]*4 [~ g1]*4>").s("bass").lpf(1400)
$: chord("<Am Am F G>").s("pad").gain(0.7)
$: note("[a4 c5 e5 c5]*2").s("pluck").degradeBy(0.25).gain(0.35)
```

The Examples menu has house, disco and techno loops, plus two UK garage (2-step, speed garage) and two boom bap (classic, jazzy) beats. The reference beside the editor lists every function, including `.struct("x ~ x ~")` to put chords or bass on a rhythm and `setswing()` / `sethumanize()` to set the groove from code. Mini-notation supports `~` rests, `[a b]` to squeeze notes into one step, `<a b>` to alternate each bar, `a*4` to repeat, `a!3` to copy, `a?` for maybe, and `a, b` to play both at once.

**Keys and looper.** Play with your computer keyboard (`A` to `'` are the white keys, `W` to `P` the black keys, `Z`/`X` change octave) or tap the on-screen piano. It names the chord you're holding, inversions included. **Chord mode** turns each key into a full chord from the key you pick, so anyone can play a progression. **Record loop** layers what you play over 1, 2 or 4 bars, in time with the code and the drum machine.

**Chord finder.** Load a track onto a deck and it finds the chords beat by beat, shows them above the waveform, and estimates the key with its Camelot code (for example `4A`). **Chords to code** turns the next 8 bars of chords, from a deck or from your loop, into a `chord("<…>")` line in the editor.

**Two decks and a mixer.** Each deck starts with a demo loop. You can also drop in your own MP3, WAV, OGG or M4A file. Decks have cue, loop, tempo ±20%, tap tempo, BPM detection and Sync (matches tempo and beat). The mixer has 3-band EQ, a filter that sweeps from low-pass to high-pass, channel faders and an equal-power crossfader.

**Drum machine.** A 16-step grid with kick, snare, clap, rim, hat, open hat, shaker, tom, cowbell and crash. Click a step to cycle it: on, accent, ghost (soft), off. It shares its tempo with the live code, and on a phone each drum shows as two lines of 8 steps.

**Groove.** **Add groove** sets swing and humanize, accents the off-beat hats, and adds ghost snares and shaker in one click. You can also pick a feel (house bounce, UK garage shuffle, lazy hip-hop, triplet shuffle) or set the Swing (50–75%) and Humanize sliders yourself. Groove applies to the drums, the live code and your loop. In code, `.swing(62)` and `.humanize(0.3)` set it for one layer.

Live-code drum names: `bd sd cp hh oh rim lt mt ht conga sh cb cr rd 808`.

All sounds are synthesized with the Web Audio API, so there are no sample downloads.

## Booth Orchestra (`orchestra/`)

A separate app: you describe music in plain words, by typing or speaking, and Claude writes it as an orchestral score. The score is shown as real sheet music that a player could read, and the orchestra plays it, highlighting each bar as it goes.

- **Instruments (all real recordings):** piccolo, 2 flutes, oboe, clarinet, bassoon, 2 horns, trumpet, trombone, tuba, timpani, bass drum, snare drum, cymbals, triangle, glockenspiel, xylophone, harp, violins I and II, violas, cellos and basses. Each has a real playing range and a limit on how many notes it can play at once. Anything Claude writes outside a range is moved by an octave.
- **Playing styles:** long notes and staccato for winds and brass; arco, pizzicato (plucked) and tremolo for strings; rolls for timpani and percussion. Softer dynamics sound darker as well as quieter.
- **Sound:** 360 recordings from VSCO 2 Community Edition (CC0), 20 MB in `orchestra/samples/`, with a manifest of which notes each instrument has. The page loads only the instruments in the current score. `orchestra/tools/build_samples.py` rebuilds them from a VSCO checkout: it checks each file's real pitch (the library numbers octaves one lower than standard) and trims, normalizes and encodes it.
- **Hum a tune:** after a one-bar count-in, the page listens through the mic, detects the pitch and rhythm of what you hum, and writes it as notes.
- **Wind and noise:** the mic is filtered (below 100 Hz and above 2 kHz cut), the count-in bar measures background noise to set a gate, and very short blips are dropped. **Clean up** folds short out-of-key notes a semitone from a neighbour into the next-door note; **Match score key** transposes a tune into the score's key. Both save a new copy.
- **My tunes:** every tune you hum is saved privately and comes back when you reopen the page. You can play a tune on any instrument, add it to the score, copy it as text (for example `D5 1, F#5 1, A5 2`), or paste text back in to load it. Claude sees your tunes and can harmonise or develop them when you ask.
- **Also:** undo, a tempo control, loop, and Copy notation, which copies the score in ABC format.
