"""Render one zebra per chapter on the Tiiny (FLUX.2-klein-4B with the house zebra as reference).
Usage: python batch.py [slug ...]   (no slugs: all). Skips a render whose file already exists."""
import subprocess, sys, time, os

PLM = "C:/Projects/pocket-lab-manager/out/plm.exe"
D = "C:/Projects/.zebra-tmp/zz_mascots"
REF = D + "/ref_bugnet.png"
PRE = ("The same cartoon zebra character from the reference image, same art style: bold black "
       "outlines, brown mane, pink ears, grey muzzle, big friendly eyes, black and white stripes. ")
POST = (" Lively, natural pose for the action, not standing stiffly. Full body, centred, plain pure white background, no text, no letters, no words, "
        "no numbers, children's book illustration.")

SCENES = [
 ("before-start", "The zebra stands at the bottom of a short, friendly staircase of three big colourful toy blocks, one hoof lifted onto the first block, looking up at the next one with an eager, slightly nervous smile."),
 ("production", "The zebra is a pilot in a leather cap and goggles, ticking items off a clipboard checklist with a pencil, a small red toy propeller plane parked beside it."),
 ("values-types", "The zebra happily sorts colourful toy blocks of different shapes (cubes, balls, pyramids) into three wooden crates, each crate holding one shape."),
 ("collections", "The zebra carries a tall, slightly wobbly stack of colourful gift boxes, balancing it carefully with a cheeky grin."),
 ("functions", "The zebra turns the crank of a small whimsical machine: a red ball drops into a funnel on top and a yellow star pops out of a chute at the side."),
 ("control-flow", "The zebra stands at a wooden signpost where a path forks, arrows pointing left and right, tapping its chin thoughtfully."),
 ("strings", "The zebra holds up a long string of colourful beads like a necklace, each bead a different shape: heart, star, moon, flower."),
 ("classes", "The zebra wears a white baker's hat and presses a zebra-shaped cookie cutter into dough, a tray of identical zebra-shaped cookies beside it."),
 ("structs", "The zebra proudly holds up a neat bento box with tidy compartments of colourful food."),
 ("interfaces", "The zebra plugs a big friendly cartoon electrical plug into a wall socket, little sparkles around the plug."),
 ("mixins", "The zebra wears an apron and stirs a big mixing bowl with a wooden spoon, an egg, a bag of flour and cherries beside it."),
 ("properties", "The zebra measures its own height with a yellow measuring tape, looking pleased."),
 ("modules", "The zebra fits together big colourful jigsaw puzzle pieces, one piece held up ready to click in."),
 ("nil-safety", "The zebra wears a small yellow safety helmet and peeks curiously into an empty cardboard box."),
 ("errors", "The zebra catches a falling red warning triangle in a baseball mitt, looking relieved."),
 ("generics", "The zebra holds up a big ring of many different keys, one golden master key shining."),
 ("memory", "The zebra sweeps the floor with a broom beside a tidy shelf of neatly stacked boxes."),
 ("concurrency", "The zebra cheerfully juggles four colourful balls at once."),
 ("pipelines", "The zebra is a plumber joining colourful pipes with a big wrench, water flowing from one pipe into the next."),
 ("cli-tool", "The zebra proudly holds an oversized red pocket multi-tool with its blades and gadgets folded out."),
 ("http-data", "The zebra is a waiter in a bow tie carrying a silver tray with a small colourful bar chart standing on it."),
 ("gui", "The zebra wears a beret and paints a picture of a computer window with round buttons on a canvas on an easel."),
 ("stdlib-tour", "The zebra is a tour guide holding up a little flag on a stick, a big open toolbox at its feet."),
 ("file-io", "The zebra carries a tall stack of manila folders and papers, a few papers fluttering."),
 ("regex", "The zebra shakes a kitchen sieve full of colourful pebbles; only star-shaped pebbles fall through into a bowl below."),
 ("where-next", "The zebra wears a backpack and a little explorer hat, waving goodbye over its shoulder as it sets off walking, a trail of small hoofprints behind it. No landscape, no hills, no path, no scenery."),
 ("grammar", "The zebra stands at a wooden lectern with a huge open book, one hoof raised as if explaining."),
 ("stdlib-ref", "The zebra is a librarian with round glasses pulling a card from a wooden card catalogue drawer."),
 ("attributes", "The zebra sticks colourful round labels and tags onto a row of boxes."),
 ("command-line", "The zebra types on a retro computer terminal with a glowing green screen."),
 ("quickstart", "The zebra sprints happily holding a stopwatch, dust puffs behind its hooves."),
 ("cheatsheet", "The zebra winks, holding a small index card, a pencil tucked behind its ear."),
]
SEEDS = [11, 23]

want = set(sys.argv[1:])
for slug, scene in SCENES:
    if want and slug not in want:
        continue
    for seed in SEEDS:
        out = f"{D}/raw/{slug}_{seed}.png"
        if os.path.exists(out):
            continue
        os.makedirs(D + "/raw", exist_ok=True)
        t = time.time()
        r = subprocess.run([PLM, "image", "FLUX.2-klein-4B", PRE + scene + POST, "--ref", REF,
                            "--size", "1024x1024", "--seed", str(seed), "-o", out],
                           capture_output=True, text=True, cwd="C:/Projects/pocket-lab-manager")
        ok = r.returncode == 0 and os.path.exists(out)
        print(f"{slug} seed {seed}: {'ok' if ok else 'FAILED rc=%d %s' % (r.returncode, (r.stderr or r.stdout).strip()[-200:])} {time.time()-t:.0f}s", flush=True)
print("batch done", flush=True)
