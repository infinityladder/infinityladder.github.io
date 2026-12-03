#!/usr/bin/env python3
"""Generates the static, crawlable pages of the free timer library.

    python scripts/generate-timer-pages.py

The library at /products/complete-interval-timer/timers/ is searched in the
browser from library.json, so search engines see little of it. This script
writes plain HTML pages that GitHub Pages builds as they are (no plugins):

- timers/<category>/index.html           one page per category: what the kind of
                                         timer is, how to use it, and every timer
                                         in it with a Download link
- timers/<category>/<timer>/index.html   a page for the most searched-for timers:
                                         the full interval breakdown, the other
                                         lengths and levels, and HowTo data
- timers/index.html                      the block between the GENERATED markers:
                                         crawlable category links and popular timers

Inputs are library.json and files/*.json, which interval_timer's
tool/timer_library/build.py writes. Run this script again after that one.

Standard library only. Running it twice gives identical output; pages it made
earlier that are no longer wanted are deleted (only files carrying the
GENERATED_BY marker are ever touched).
"""

from __future__ import annotations

import html
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB_DIR = ROOT / "products" / "complete-interval-timer" / "timers"
BASE = "/products/complete-interval-timer/timers/"
APP_URL = "/products/complete-interval-timer/"
PLAY_URL = "https://play.google.com/store/apps/details?id=com.malingaperera.interval_timer"
BADGE = "/images/site/GetItOnGooglePlay_Badge_Web_color_English.png"
GENERATED_BY = "scripts/generate-timer-pages.py"
MARK_START = "<!-- GENERATED:timer-pages:start (scripts/generate-timer-pages.py rewrites this block) -->"
MARK_END = "<!-- GENERATED:timer-pages:end -->"

# --------------------------------------------------------------------------
# Category pages: slug, page title, H1, meta description, lead and intro.
# The intro is HTML (trusted, written here) and should say what this kind of
# timer is and how to use one, so each page is useful on its own.
# --------------------------------------------------------------------------
CATEGORIES = {
    "hiit": {
        "slug": "hiit-tabata",
        "title": "Free Tabata & HIIT Timers: Tabata, EMOM, AMRAP, 7-Minute",
        "h1": "Free Tabata and HIIT timers",
        "noun": "HIIT timers",
        "description": "Free Tabata, HIIT, EMOM, AMRAP and 7-minute workout timers with every interval listed. "
                       "Download one and import it into the Complete Interval Timer app.",
        "lead": "Ready-made high-intensity interval timers: classic 20/10 Tabata, 30/30 to 50/10 HIIT, EMOM, AMRAP, "
                "pyramids and the 7-minute workout, from beginner to advanced.",
        "intro": """
<h2>What a HIIT or Tabata timer does</h2>
<p>High-intensity interval training alternates short, hard efforts with short recoveries. The timer is the
whole workout: it tells you when to go and when to stop, so you can put the effort into the work instead of
watching a clock.</p>
<ul>
  <li><strong>Tabata</strong> is 8 rounds of 20 seconds all-out work and 10 seconds rest: 4 minutes per block.
  It comes from Izumi Tabata's 1996 study. The longer timers here stack several Tabata blocks with a minute between them.</li>
  <li><strong>Work/rest intervals</strong> such as 30/30, 40/20 or 45/15 are named for their seconds of work and rest.
  More work and less rest is harder: start at 20/40 or 30/30 if you are new.</li>
  <li><strong>EMOM</strong> (every minute on the minute) gives each minute a work block and leaves the rest of the minute to recover.</li>
  <li><strong>AMRAP</strong> (as many rounds as possible) is one long block: repeat a short circuit until the time runs out and count your rounds.</li>
  <li>The <strong>7-minute workout</strong> is 12 bodyweight moves, 30 seconds each, with 10 seconds to switch.</li>
</ul>
<h2>How to use these timers</h2>
<p>Warm up for 5 minutes first. Pick a level you can finish with good form; going hard means hard for you, not a
number. The voice announces every move, so you can leave your phone on the floor. Each timer can be edited in the app
after you import it if you want to swap a move or change the times.</p>
""",
    },
    "strength": {
        "slug": "strength",
        "title": "Free Strength Workout Timers: Dumbbell, Kettlebell, Band",
        "h1": "Free strength workout timers",
        "noun": "strength timers",
        "description": "Free timed strength workouts with dumbbells, kettlebells, resistance bands or bodyweight: "
                       "straight sets, circuits, supersets, EMOMs and complexes for every level.",
        "lead": "Timed strength sessions for bodyweight, dumbbells, kettlebells and resistance bands: straight sets, "
                "circuits, supersets, EMOMs, Tabata finishers and dumbbell complexes.",
        "intro": """
<h2>Why use a timer for strength training</h2>
<p>A timer keeps your rest honest. Rest periods are part of the programme: too long and the session drags,
too short and your sets fall apart. These timers fix the work time and the rest between sets and exercises,
so you can concentrate on the lift.</p>
<ul>
  <li><strong>Straight sets</strong> finish every set of one exercise before moving to the next.</li>
  <li><strong>Circuits</strong> do one set of each exercise in turn, then go round again. More conditioning, less waiting.</li>
  <li><strong>Supersets</strong> pair two moves back to back; the timer tells you when to switch.</li>
  <li><strong>Complexes</strong> chain several dumbbell moves without putting the weights down.</li>
</ul>
<h2>How to use these timers</h2>
<p>Work sets are timed rather than counted: do steady, controlled reps for the whole work period. Choose a weight you could
lift for a few more reps at the end of each set. Beginner timers have fewer sets and more rest; advanced ones add sets and cut rest.
One-sided moves have a short switch in the middle of the set.</p>
""",
    },
    "core": {
        "slug": "core-abs",
        "title": "Free Core & Abs Workout Timers: Planks, Abs Circuits, Pilates",
        "h1": "Free core and abs workout timers",
        "noun": "core and abs timers",
        "description": "Free core and abs workout timers: plank challenges, 5 to 20 minute abs circuits, standing abs, "
                       "ab ladders and Pilates mat sessions, with every interval listed.",
        "lead": "Plank challenges, quick abs circuits from 5 to 20 minutes, standing core, ab ladders, core Tabata and "
                "Pilates-style mat sessions.",
        "intro": """
<h2>What these core timers are</h2>
<p>Core training works best little and often. These timers run short circuits of crunches, holds and
rotations with fixed work and rest, so a 10-minute abs session is exactly 10 minutes.</p>
<ul>
  <li><strong>Plank challenges</strong> repeat holds of 20 to 60 seconds with rest between.</li>
  <li><strong>Abs circuits</strong> rotate several moves for 5 to 20 minutes.</li>
  <li><strong>Ab ladders</strong> add time to every round, so the last round is the longest.</li>
  <li><strong>Standing abs</strong> need no floor work, which helps if getting down to a mat is hard.</li>
</ul>
<h2>How to use these timers</h2>
<p>Keep your lower back in a comfortable position and breathe through the holds. If a move hurts your back or neck,
swap it for an easier one in the app. Two or three short sessions a week, added to your other training, is plenty.</p>
""",
    },
    "cardio": {
        "slug": "running-cardio",
        "title": "Free Running & Cardio Interval Timers: Run/Walk, Sprints, Bike",
        "h1": "Free running and cardio interval timers",
        "noun": "running and cardio timers",
        "description": "Free run/walk interval plans, sprint intervals, Norwegian 4x4, hill repeats, treadmill, bike, "
                       "rowing and jump rope timers. See every interval, then download.",
        "lead": "A nine-week run/walk plan, run/walk ratios, sprints, Norwegian 4x4, hill repeats, tempo runs, and interval "
                "sessions for the bike, rower, treadmill, elliptical, stairs and jump rope.",
        "intro": """
<h2>What a running interval timer does</h2>
<p>Interval timers let you run without watching your watch. The voice says "Run" or "Walk", "Hard" or "Easy", so
you can keep your eyes on the path.</p>
<ul>
  <li><strong>Run/walk plan (weeks 1 to 9)</strong>: a beginner progression from short runs between walks to 30 minutes of running,
  in the spirit of couch-to-5K programmes. Do each week's timer three times before moving on.</li>
  <li><strong>Run/walk ratios</strong> such as 1:1, 2:1 or 4:1 minutes, for any run length.</li>
  <li><strong>Sprint intervals and hill repeats</strong> pair short hard efforts with long easy recoveries.</li>
  <li><strong>Norwegian 4x4</strong>: 4 &times; 4 minutes hard (about 85&ndash;95% of maximum heart rate) with 3 minutes easy between.</li>
  <li><strong>Bike, rower, jump rope and stairs</strong>: the same idea for indoor cardio and spin-style classes.</li>
</ul>
<h2>How to use these timers</h2>
<p>Every session starts with an easy warm-up and ends with a cool-down. Run the easy parts truly easy: you should be able to talk.
If a week of the run/walk plan feels too hard, repeat it before moving on. Put the phone in a pocket or armband; the voice
cues come through headphones.</p>
""",
    },
    "boxing": {
        "slug": "boxing",
        "title": "Free Boxing Round Timers: Boxing, MMA, Muay Thai, Heavy Bag",
        "h1": "Free boxing and combat round timers",
        "noun": "boxing and combat timers",
        "description": "Free boxing round timers (3 min rounds, 1 min rest), MMA, Muay Thai, kickboxing, BJJ and wrestling "
                       "round timers, plus heavy bag, shadowboxing and boxing HIIT sessions.",
        "lead": "Round timers for boxing, MMA, Muay Thai, kickboxing, BJJ, judo and wrestling, plus heavy bag, shadowboxing, "
                "footwork and boxing conditioning sessions.",
        "intro": """
<h2>What a boxing round timer does</h2>
<p>A round timer runs fixed rounds with fixed rest, like a gym bell. Use it for sparring, pad work, the heavy bag or
shadowboxing.</p>
<ul>
  <li><strong>Professional boxing</strong> rounds are 3 minutes with 1 minute rest, up to 12 rounds.</li>
  <li><strong>Amateur boxing</strong> is usually 3 rounds of 3 minutes with 1 minute rest; 2-minute and 1-minute rounds
  suit beginners and fast-paced conditioning.</li>
  <li><strong>MMA</strong> rounds are 5 minutes with 1 minute rest: 3 rounds, or 5 for championship fights.</li>
  <li><strong>Muay Thai</strong>, kickboxing, BJJ rolls, judo randori and wrestling each have their own round and rest lengths.</li>
  <li><strong>Drill sessions</strong> (heavy bag, shadowboxing combos, footwork, defence) name a focus for every round.</li>
</ul>
<h2>How to use these timers</h2>
<p>Warm up with a few minutes of skipping or shadowboxing first. Wrap your hands for bag and pad work. The timer
announces each round and the rest, so you can keep your gloves on.</p>
""",
    },
    "yoga": {
        "slug": "yoga",
        "title": "Free Yoga Timers: Sun Salutations, Yin, Yoga for Runners",
        "h1": "Free yoga timers",
        "noun": "yoga timers",
        "description": "Free yoga timers that call out every pose: morning and bedtime flows, sun salutations, yin and "
                       "restorative holds, yoga for runners, desk yoga and more, from 8 to 75 minutes.",
        "lead": "Yoga sequences that call out each pose and time the holds: morning wake-ups, bedtime wind-downs, sun "
                "salutations, yin, restorative, yoga for runners, cyclists and golfers, desk yoga and more.",
        "intro": """
<h2>What a yoga timer does</h2>
<p>Each timer is a sequence of poses. The voice names the next pose and the timer holds it for you, so you can close
your eyes instead of counting breaths or looking at a screen. One-sided poses switch sides halfway with a short pause.</p>
<ul>
  <li><strong>Flows</strong> move through poses at a steady pace: sun salutations, vinyasa, power yoga.</li>
  <li><strong>Yin and restorative</strong> timers hold each pose for several minutes.</li>
  <li><strong>Targeted sequences</strong> focus on hips, hamstrings, lower back, neck and shoulders, or a sport.</li>
</ul>
<h2>How to use these timers</h2>
<p>Most sequences come in four lengths, from under 10 minutes to about half an hour. Start short. Move into each pose
slowly, never force a stretch, and use blocks or cushions if they help. If you do not know a pose, look it up before you
start so you can follow the voice.</p>
""",
    },
    "stretching": {
        "slug": "stretching-mobility",
        "title": "Free Stretching & Mobility Timers: Warm-Ups and Cool-Downs",
        "h1": "Free stretching and mobility timers",
        "noun": "stretching and mobility timers",
        "description": "Free stretching timers: full body stretch, post-run stretch, cool-downs, dynamic warm-ups, hip, "
                       "shoulder and lower back mobility, splits prep and more, from 4 to 22 minutes.",
        "lead": "Stretching and mobility routines with timed holds: full body, post-run and post-workout cool-downs, dynamic "
                "warm-ups, and focused sessions for hips, shoulders, back, hamstrings, calves and wrists.",
        "intro": """
<h2>What a stretching timer does</h2>
<p>Static stretches are usually held for 20 to 60 seconds. Holding them by feel tends to cut them short, so these timers
count each hold and announce the next stretch. Stretches for one side switch halfway.</p>
<ul>
  <li><strong>Holds</strong>: static stretches for cool-downs, flexibility and before bed.</li>
  <li><strong>Dynamic warm-ups</strong>: moving drills such as leg swings and arm circles, better before running, lifting or sport.</li>
  <li><strong>Targeted mobility</strong>: hips, shoulders, upper back, ankles, wrists and tech neck.</li>
</ul>
<h2>How to use these timers</h2>
<p>Stretch to mild tension, never pain, and keep breathing. Use the dynamic warm-ups before exercise and the static
holds after it or at the end of the day. Most routines come in several lengths, so you can pick one that fits.</p>
""",
    },
    "gentle": {
        "slug": "gentle-low-impact",
        "title": "Free Low-Impact Workout Timers: Chair, Balance, Joint-Friendly",
        "h1": "Free gentle and low-impact workout timers",
        "noun": "gentle and low-impact timers",
        "description": "Free gentle workout timers: chair workouts, seated cardio, standing balance, wall workouts, "
                       "knee- and back-friendly routines, tai chi inspired flows and more.",
        "lead": "Gentle routines for beginners, older adults and anyone avoiding jumping: chair and seated workouts, balance,"
                " wall workouts, knee- and back-friendly sessions, tai chi inspired flows and office movement breaks.",
        "intro": """
<h2>What these gentle timers are</h2>
<p>These are circuits with no jumping and plenty of rest. Many can be done seated or holding a chair or wall for support.
The timer calls out each move, so you can follow along without reading a screen.</p>
<ul>
  <li><strong>Chair and seated</strong> workouts for strength and cardio without standing for long.</li>
  <li><strong>Balance</strong> routines, done next to a sturdy chair or counter.</li>
  <li><strong>Joint-friendly</strong> sessions that avoid deep knee bends or heavy back loading.</li>
</ul>
<h2>How to use these timers</h2>
<p>Go at your own pace: the work time is the most you need to do, not a target. Keep a chair or wall within reach
for anything standing. If you have a health condition or are returning from injury, check with a doctor or physiotherapist first.</p>
""",
    },
    "mind": {
        "slug": "breathing-meditation",
        "title": "Free Breathing & Meditation Timers: Box Breathing, 4-7-8",
        "h1": "Free breathing and meditation timers",
        "noun": "breathing and meditation timers",
        "description": "Free breathing and meditation timers: box breathing, 4-7-8 breathing, coherent breathing, "
                       "physiological sigh, guided meditation stages and silent sits with interval bells.",
        "lead": "Breathing practice (box, 4-7-8, coherent, physiological sigh, alternate nostril), meditations in named stages,"
                " and silent sits with an interval bell, from 3 to 90 minutes.",
        "intro": """
<h2>What a breathing or meditation timer does</h2>
<p>A meditation timer lets you stop thinking about time. You close your eyes and the timer tells you when a stage
starts and ends.</p>
<ul>
  <li><strong>Breathing timers</strong> alternate blocks of a technique with natural breathing.
  <em>Box breathing</em> is in 4, hold 4, out 4, hold 4; <em>4-7-8</em> is in 4, hold 7, out 8;
  <em>coherent breathing</em> is about six slow breaths a minute. You keep the count; the timer keeps the blocks.</li>
  <li><strong>Guided stages</strong> name each part of a meditation (settle, follow the breath, open awareness) without a script.</li>
  <li><strong>Interval bells</strong> are silent sits with a soft beep every few minutes and no voice.</li>
</ul>
<h2>How to use these timers</h2>
<p>Sit or lie comfortably. With breathing techniques, stop and breathe normally if you feel light-headed, and keep
breath holds gentle. Start with the shortest version and build up.</p>
""",
    },
    "focus": {
        "slug": "pomodoro-study",
        "title": "Free Pomodoro & Study Timers: 25/5, 50/10, 52/17, Deep Work",
        "h1": "Free Pomodoro, focus and study timers",
        "noun": "focus and study timers",
        "description": "Free Pomodoro timers (25/5), 50/10 and 52/17 focus timers, 90-minute deep work blocks, exam "
                       "revision, writing sprints and music, language and coding practice timers.",
        "lead": "Focus and break timers for work and study: the classic Pomodoro, 50/10, 52/17 and 90-minute deep work, "
                "plus routines for exam revision, writing, coding, music and language practice.",
        "intro": """
<h2>What a Pomodoro or focus timer does</h2>
<p>The Pomodoro Technique, created by Francesco Cirillo, splits work into 25-minute focus blocks with 5-minute breaks.
Fixed blocks make it easier to start and harder to drift, and the breaks stop long sessions from wearing you out.</p>
<ul>
  <li><strong>Pomodoro</strong>: 25 minutes on, 5 off. After four, take a longer break.</li>
  <li><strong>Longer blocks</strong> (50/10, 52/17, 90/20) suit deep work that takes a while to get into.</li>
  <li><strong>Practice routines</strong> split a session into stages, such as warm-up, new material and review for music or languages.</li>
</ul>
<h2>How to use these timers</h2>
<p>Decide what you will work on before you press start. During a block, write down distractions and come back to them in the
break. Use breaks to stand up and look away from the screen. The timer runs with the screen off and the voice announces
each block.</p>
""",
    },
}

# Short explanation shown on each timer page, by format. Keep these accurate
# for every timer of that format in library.json.
FORMAT_NOTES = {
    "Tabata": "Tabata intervals are 20 seconds of maximum effort followed by 10 seconds of rest, 8 times: 4 minutes per block. "
              "Go as hard as you safely can in every work interval; the short rest is meant to leave you not quite recovered.",
    "EMOM": "EMOM means every minute on the minute. Each minute starts with a work block and the rest of the minute is recovery; "
            "if you finish the work early, you rest longer.",
    "AMRAP": "AMRAP means as many rounds as possible. Repeat the circuit at a steady pace until the timer ends, and write down "
             "your rounds so you can beat them next time.",
    "Intervals": "Work hard during each work interval and recover during the rest. Pick a pace you can hold for every round: "
                 "the last interval should be as good as the first.",
    "Circuit": "A circuit runs through each exercise in turn. Keep moving with good form during the work time, and use the short "
               "rests to get into position for the next move.",
    "Straight sets": "Straight sets finish all the sets of one exercise before moving on. Rest between sets is short; rest between "
                     "exercises is longer, for changing weights or position.",
    "Supersets": "Each superset pairs two moves in one set: do the first, switch when the timer tells you, then do the second.",
    "Complex": "A complex chains several moves with the same dumbbells. Pick a weight you can manage for the weakest move.",
    "Pyramid": "A pyramid gets longer and then shorter again: the middle intervals are the hardest, so pace the early ones.",
    "Ladder": "A ladder adds time each round, so the last round is the longest. Start easy enough to finish.",
    "Holds": "Each step is a timed hold. Ease into it, breathe slowly and stay at mild tension, never pain. One-sided holds "
             "switch sides halfway.",
    "Flow": "The voice names each pose or move as it starts. Move slowly between them, and switch sides halfway through "
            "one-sided poses when the timer pauses.",
    "Dynamic": "Dynamic warm-ups are moving stretches. Start small and make each movement bigger as you warm up.",
    "Round timer": "A round timer runs fixed rounds with fixed rest, like a gym bell. Work the whole round and recover fully in "
                   "the rest.",
    "Rounds": "Each round names a focus. Work the whole round and use the rest to shake out and breathe.",
    "Drills": "Each block names a drill. Stay sharp and technical rather than just fast.",
    "Run/walk": "Run when the voice says run and walk when it says walk. Run at an easy, conversational pace: the walk breaks are "
                "what make the total distance possible.",
    "Tempo": "Tempo efforts are comfortably hard: faster than easy running or riding, but steady enough to hold for the whole block.",
    "Strides": "Strides are short, relaxed accelerations to near top speed after an easy run, with full recovery between them.",
    "Endurance": "Ride at a steady, easy effort you could keep up for much longer.",
    "Class": "A spin-class structure: warm-up, blocks of climbs and sprints, then a cool-down. Set the resistance by feel.",
    "Breathing blocks": "Blocks of the breathing technique alternate with natural breathing. Keep your own count; the timer "
                        "only marks the blocks. Stop and breathe normally if you feel light-headed.",
    "Guided stages": "The voice names each stage of the meditation as it starts. There is no script: use the stage name as "
                     "your instruction and come back to it when your mind wanders.",
    "Interval bells": "A silent sit with a soft beep at each interval and no voice. Use the bells to check your posture and "
                      "return to your practice.",
    "Time blocks": "Each block is announced as it starts. Work on one thing during a focus block and step away from the screen "
                   "during breaks.",
}

# Search terms the page title uses for each format ("Tabata Burpees: free Tabata timer").
FORMAT_NOUN = {
    "Tabata": "Tabata timer", "EMOM": "EMOM timer", "AMRAP": "AMRAP timer", "Round timer": "round timer",
    "Run/walk": "run/walk interval timer", "Breathing blocks": "breathing timer", "Guided stages": "meditation timer",
    "Interval bells": "meditation bell timer", "Pyramid": "pyramid interval timer",
}
CATEGORY_NOUN = {
    "hiit": "HIIT timer", "strength": "workout timer", "core": "core workout timer", "cardio": "interval timer",
    "boxing": "boxing timer", "yoga": "yoga timer", "stretching": "stretching timer", "gentle": "workout timer",
    "mind": "meditation timer", "focus": "focus timer",
}

# Timers that always get their own page, in the order they are shown as
# "popular". Chosen for what people search for. Missing ids are reported and
# skipped, so the list survives library changes.
CURATED = [
    # hiit
    "tabata-burpees", "7-minute-workout-classic", "emom-12-full-body", "hiit-full-body-30-30-x2",
    "tabata-full-body-x4", "amrap-10-beginner", "tabata-squats", "tabata-jumping-jacks", "tabata-mountain-climbers",
    "tabata-low-impact-x2", "7-minute-workout-low-impact", "7-minute-workout-advanced", "emom-10-full-body",
    "emom-20-full-body", "hiit-full-body-40-20-x3", "hiit-low-impact-20-40-x2", "amrap-20-chipper",
    "pyramid-full-body-40s",
    # strength
    "dumbbell-full-body-circuit-beginner", "bodyweight-full-body-circuit-beginner", "kettlebell-swing-intervals-10-min",
    "dumbbell-arms-circuit-intermediate", "dumbbell-emom-12", "kettlebell-emom-12", "dumbbell-tabata-thrusters",
    "kettlebell-tabata-swing",
    # core
    "plank-challenge-30s", "abs-10-minute-beginner", "abs-5-minute-beginner", "pilates-mat-15-min-beginner",
    "standing-abs-x2-beginner", "core-tabata-x2", "ab-ladder-beginner",
    # cardio
    "run-walk-plan-week-1", "norwegian-4x4-run", "sprint-intervals-30-30-x10", "run-walk-1min-1min-30-min",
    "jump-rope-30-30-x10", "spin-class-30", "run-walk-plan-week-2", "run-walk-plan-week-3", "run-walk-plan-week-4",
    "run-walk-plan-week-5", "run-walk-plan-week-6", "run-walk-plan-week-7", "run-walk-plan-week-8",
    "run-walk-plan-week-9", "run-walk-30s-30s-20-min", "run-walk-2min-1min-30-min",
    "norwegian-4x4-bike", "norwegian-4x4-row",
    "sprint-intervals-10-50-x10", "hill-repeats-x6", "fartlek-mix-26-min", "tempo-run-20-min", "interval-walking-30-min",
    "treadmill-intervals-30-min-beginner", "easy-run-with-6-strides", "jump-rope-tabata",
    "bike-tabata", "row-8x2-min", "stair-climb-intervals-x8", "elliptical-intervals-20-min-beginner",
    # boxing
    "boxing-pro-12-rounds", "boxing-amateur-3-rounds", "mma-3-rounds", "muay-thai-5-rounds", "heavy-bag-6x3",
    "shadowboxing-combos-x6", "boxing-pro-6-rounds", "boxing-2-minute-rounds-x6", "boxing-1-minute-rounds-x10", "mma-championship-5-rounds",
    "kickboxing-3-rounds", "bjj-rolling-5x6", "wrestling-3x2", "judo-randori-5x4", "taekwondo-3x2",
    "boxing-hiit-beginner", "boxing-tabata-beginner", "speed-bag-rounds",
    # yoga (every other yoga sequence gets one page through FAMILY_CATEGORIES)
    "yoga-for-runners-15-min", "sun-salutation-a-yoga-10-min", "morning-wake-up-yoga-9-min", "yin-yoga-35-min",
    "bedtime-wind-down-yoga-10-min", "desk-yoga-10-min",
    # stretching
    "post-run-stretch-12-min", "full-body-stretch-10-min", "dynamic-warm-up-for-running-12-min", "hip-mobility-14-min",
    "before-bed-stretch-10-min", "desk-break-stretch-11-min",
    # gentle
    "chair-workout-8-min", "standing-balance-8-min", "wall-workout-18-min", "tai-chi-inspired-flow-12-min",
    "knee-friendly-workout-12-min", "low-impact-cardio-8-min",
    # mind
    "4-7-8-breathing-5-min", "box-breathing-5-min", "coherent-breathing-11-min", "physiological-sigh-4-min",
    "mindfulness-meditation-10-min", "body-scan-10-min", "sleep-wind-down-10-min", "silent-sit-20-min-bell-every-5",
    # focus
    "pomodoro-classic", "focus-50-10", "focus-52-17", "deep-work-90-20", "exam-revision-2-hours",
    "study-with-movement-breaks", "pomodoro-x2", "pomodoro-x8-workday", "short-focus-15-3", "focus-20-5", "focus-30-5",
    "focus-45-15", "focus-60-10", "focus-40-10", "deep-work-4-hours", "exam-revision-1-hour", "study-session-3-hours",
    "writing-sprints-25-5", "language-learning-30-min", "music-practice-30-min", "piano-practice-30-min",
    "guitar-practice-30-min", "homework-routine-kids", "meeting-timebox-15-stand-up", "coding-deep-work",
]

# In these categories every family (the same routine in different lengths)
# gets one page, because each is its own topic ("yoga for golfers", "tech neck").
FAMILY_CATEGORIES = {"yoga", "stretching", "gentle", "mind"}
FAMILY_TARGET_MINUTES = {"mind": 10}  # which length represents a family; default 15

POPULAR_PER_CATEGORY = 6   # links per category on the main library page
POPULAR_CARDS = 12         # cards at the top of a category page (the rest are linked from its table)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def esc(text) -> str:
    return html.escape(str(text), quote=True)


def fmt_s(seconds: int) -> str:
    """'45 s', '2 min', '1 min 30 s', '1 h 15 min' (as the app's library tool writes them)."""
    seconds = int(round(seconds))
    if seconds < 60:
        return f"{seconds} s"
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    parts = []
    if h:
        parts.append(f"{h} h")
    if m:
        parts.append(f"{m} min")
    if s:
        parts.append(f"{s} s")
    return " ".join(parts)


def clock(seconds: int) -> str:
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def iso_duration(seconds: int) -> str:
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    out = "PT"
    if h:
        out += f"{h}H"
    if m:
        out += f"{m}M"
    if s or out == "PT":
        out += f"{s}S"
    return out


def length_label(minutes: float) -> str:
    """Same rounding as the cards in timers.js."""
    m = int(round(minutes))
    if m < 60:
        return f"{m} min"
    h, r = divmod(m, 60)
    return f"{h} h {r} min" if r else f"{h} h"


def equipment_label(t) -> str:
    eq = [e for e in t["equipment"] if e != "None"]
    return ", ".join(eq) if eq else "No equipment"


def family_key(name: str) -> str:
    """'Yoga for Runners 15 min' and 'Yoga for Runners 30 min' are one family."""
    n = re.sub(r" \((Beginner|Intermediate|Advanced)\)$", "", name)
    n = re.sub(r" x\d+$", "", n)
    n = re.sub(r" \d+ min$", "", n)
    n = re.sub(r" Week \d+$", "", n)
    n = re.sub(r" \d+s$", "", n)
    n = re.sub(r"^(EMOM|AMRAP) \d+ ", r"\1 ", n)
    n = re.sub(r" (Sets|Circuit)$", "", n)
    n = re.sub(r", Bell Every \d+$", "", n)
    n = re.sub(r" \d+ min$", "", n)
    return n


def timer_noun(t) -> str:
    if "pomodoro" in t["name"].lower():
        return "Pomodoro timer"
    if t["category"] == "yoga":
        return "yoga timer"
    return FORMAT_NOUN.get(t["format"], CATEGORY_NOUN[t["category"]])


def json_ld(data) -> str:
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>\n'


def front_matter(title: str, description: str, permalink: str) -> str:
    # JSON strings are valid YAML double-quoted scalars.
    return ("---\nlayout: default\n"
            f"title: {json.dumps(title, ensure_ascii=False)}\n"
            f"description: {json.dumps(description, ensure_ascii=False)}\n"
            f"permalink: {permalink}\n"
            f"generated_by: {GENERATED_BY}\n"
            "---\n"
            "<!-- Generated by scripts/generate-timer-pages.py from library.json. Do not edit by hand. -->\n")


def breadcrumbs(trail) -> tuple[str, str]:
    """trail: [(name, url or None)]; the last entry is the current page. Returns (nav html, JSON-LD)."""
    parts = []
    for i, (name, url) in enumerate(trail):
        if i < len(trail) - 1:
            parts.append(f'<a class="text-link" href="{esc(url)}">{esc(name)}</a>')
        else:
            parts.append(f'<span aria-current="page">{esc(name)}</span>')
    nav = f'<nav class="eyebrow tl-crumbs" aria-label="Breadcrumb">{" / ".join(parts)}</nav>'
    items = [{"@type": "ListItem", "position": i + 1, "name": name, "item": "{{ site.url }}" + url}
             for i, (name, url) in enumerate(trail)]
    ld = json_ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
    return nav, ld


def store_badge() -> str:
    return (f'<a class="store-badge" href="{PLAY_URL}" target="_blank" rel="noopener">'
            f'<img src="{BADGE}" alt="Get it on Google Play" width="478" height="142"></a>')


def download_link(t, cls="button", label="Download") -> str:
    return (f'<a class="{cls}" href="{BASE}files/{esc(t["id"])}.json" download="{esc(t["id"])}.json" rel="nofollow">'
            f'{label}<span class="tl-visually-hidden"> {esc(t["name"])}</span></a>')


IMPORT_STEPS = f"""
<ol>
  <li>Get <a href="{PLAY_URL}" target="_blank" rel="noopener">Complete Interval Timer</a> from Google Play (free, Android).</li>
  <li>Tap <strong>Download</strong> to save the timer file to your phone.</li>
  <li>In the app open <em>Settings &rarr; Import</em> and pick the file.</li>
  <li>Change anything you like after importing: names, times, sets.</li>
</ol>
"""

SAFETY = ('<p class="tl-note">Exercise at your own pace and stop if anything hurts. If you have a health condition, are '
          'pregnant or are returning from injury, check with a doctor or physiotherapist first. These timers are general '
          'guidance, not medical advice.</p>')
SAFETY_BY_CATEGORY = {
    "mind": ('<p class="tl-note">Breathing exercises and meditation are general wellbeing practices, not medical treatment. '
             'Keep breath holds gentle and skip them if you are pregnant or have a heart, lung or blood pressure condition '
             'unless your doctor says otherwise.</p>'),
    "focus": "",
}


def safety(cat_id: str) -> str:
    return SAFETY_BY_CATEGORY.get(cat_id, SAFETY)


# --------------------------------------------------------------------------
# Timer structure (mirrors TimerPreset.totalDurationSeconds in the app)
# --------------------------------------------------------------------------
def load_preset(tid: str) -> dict:
    path = LIB_DIR / "files" / f"{tid}.json"
    return json.loads(path.read_text(encoding="utf-8"))["presets"][0]


def steps(p: dict):
    """Each segment with its sets, work, switch, start time and the rest after it."""
    out = []
    t = p["prepare"]
    segs = p["segments"]
    for i, s in enumerate(segs):
        n = s.get("customSetCount", p["defaultSetCount"])
        w = s.get("customWorkDuration", p["work"])
        sw = s.get("switchDuration", p["switchDuration"])
        switches = sum(1 for st in s["sets"][:n] if st["hasSwitch"])
        start = t
        t += n * w + max(0, n - 1) * p["restBetweenRepeats"] + switches * sw
        rest_after = p["restBetweenSegments"] if i < len(segs) - 1 else 0
        out.append({"name": s["name"], "sets": n, "work": w, "switch": bool(switches), "switch_s": sw,
                    "set_rest": p["restBetweenRepeats"] if n > 1 else 0, "start": start, "rest_after": rest_after})
        t += rest_after
    return out, t


def switch_text(st) -> str:
    if " then " in st["name"]:
        return f"switch to the second move halfway ({fmt_s(st['switch_s'])} to switch)"
    return f"{fmt_s(st['work'] // 2)} per side, {fmt_s(st['switch_s'])} to switch"


def step_work_text(st) -> str:
    text = f"{st['sets']} &times; {fmt_s(st['work'])}" if st["sets"] > 1 else fmt_s(st["work"])
    if st["switch"]:
        text += f" ({switch_text(st)})"
    return text


def step_plain(st) -> str:
    """One sentence for HowTo JSON-LD."""
    if st["sets"] > 1:
        text = f"{st['sets']} sets of {fmt_s(st['work'])}"
        if st["set_rest"]:
            text += f" with {fmt_s(st['set_rest'])} rest between sets"
    else:
        text = fmt_s(st["work"])
    if st["switch"]:
        text += f" ({switch_text(st)})"
    if st["rest_after"]:
        text += f", then {fmt_s(st['rest_after'])} rest"
    return f"{st['name']}: {text}."


def interval_summary(p: dict, sts) -> str:
    """'8 × 20 s, 10 s rest' or '6 steps · 3 sets · 40 s work · 20 s rest between sets · 45 s between steps'."""
    if len(sts) == 1:
        st = sts[0]
        text = f"{st['sets']} × {fmt_s(st['work'])}" if st["sets"] > 1 else fmt_s(st["work"])
        if st["set_rest"]:
            text += f", {fmt_s(st['set_rest'])} rest"
        return text
    parts = [f"{len(sts)} steps"]
    sets = {st["sets"] for st in sts}
    if len(sets) == 1 and sets != {1}:
        parts.append(f"{sets.pop()} sets each")
    elif len(sets) > 1:
        parts.append("1–{} sets".format(max(sets)) if min(sets) == 1 else f"{min(sets)}–{max(sets)} sets")
    works = [st["work"] for st in sts]
    parts.append(f"{fmt_s(works[0])} each" if len(set(works)) == 1 else f"{fmt_s(min(works))}–{fmt_s(max(works))}")
    if any(st["set_rest"] for st in sts):
        parts.append(f"{fmt_s(p['restBetweenRepeats'])} rest between sets")
    if p["restBetweenSegments"]:
        parts.append(f"{fmt_s(p['restBetweenSegments'])} between steps")
    return " · ".join(parts)


# --------------------------------------------------------------------------
# Page builders
# --------------------------------------------------------------------------
def cat_url(cat_id: str) -> str:
    return f"{BASE}{CATEGORIES[cat_id]['slug']}/"


def timer_url(t) -> str:
    return f"{cat_url(t['category'])}{t['id']}/"


def meta_chips(t) -> str:
    chips = [length_label(t["minutes"]), t["level"], equipment_label(t), t["format"]]
    return '<div class="tl-meta">' + "".join(f"<span>{esc(c)}</span>" for c in chips) + "</div>"


def timer_table(rows, pages, presets, show_cat=False) -> str:
    out = ['<div class="tl-table-wrap"><table class="tl-table">',
           "<thead><tr><th scope=\"col\">Timer</th><th scope=\"col\">Length</th><th scope=\"col\">Level</th>"
           "<th scope=\"col\">Equipment</th><th scope=\"col\">Intervals</th><th scope=\"col\"><span class=\"tl-visually-hidden\">Download</span></th></tr></thead><tbody>"]
    for t in rows:
        name = esc(t["name"])
        if t["id"] in pages:
            name = f'<a href="{timer_url(t)}">{name}</a>'
        p, sts = presets[t["id"]]
        out.append(
            f"<tr><th scope=\"row\">{name}</th><td>{esc(length_label(t['minutes']))}</td><td>{esc(t['level'])}</td>"
            f"<td>{esc(equipment_label(t))}</td><td>{esc(interval_summary(p, sts))}</td>"
            f"<td>{download_link(t, cls='tl-dl')}</td></tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


def category_page(cat_id, cats_meta, timers, pages, presets, counts, popular) -> str:
    c = CATEGORIES[cat_id]
    name = cats_meta[cat_id]["name"]
    url = cat_url(cat_id)
    nav, ld = breadcrumbs([("Home", "/"), ("Products", "/products/"), ("Complete Interval Timer", APP_URL),
                           ("Timer library", BASE), (name, url)])
    in_cat = [t for t in timers if t["category"] == cat_id]
    groups = OrderedDict()
    for t in in_cat:
        groups.setdefault(t["format"], []).append(t)
    desc = c["description"]
    h = [front_matter(c["title"], desc, url), ld,
         f'<link rel="stylesheet" href="{BASE}timers.css">',
         '<div class="container timer-library tl-static">',
         '<section class="hero compact-hero">', nav,
         f"<h1>{esc(c['h1'])}</h1>",
         f'<p class="lead">{esc(c["lead"])} {len(in_cat)} free timers for the Complete Interval Timer app.</p>',
         '<div class="store-actions">', store_badge(),
         f'<a class="button ghost" href="{BASE}?cat={cat_id}">Search and filter these timers -&gt;</a>',
         "</div></section>",
         f'<section class="card tl-intro">{c["intro"].strip()}</section>']
    if popular:
        h.append(f'<section class="tl-section"><h2>Popular {esc(c["noun"])}</h2><div class="tl-results">')
        for t in popular[:POPULAR_CARDS]:
            h.append('<article class="card tl-card">'
                     f'<h3><a href="{timer_url(t)}">{esc(t["name"])}</a></h3>{meta_chips(t)}'
                     f'<p>{esc(t["description"])}</p>'
                     f'<div class="tl-actions">{download_link(t)}'
                     f'<a class="button ghost" href="{timer_url(t)}">See intervals</a></div></article>')
        h.append("</div></section>")
    h.append(f'<section class="tl-section"><h2>All {len(in_cat)} {esc(c["noun"])}</h2>')
    if len(groups) > 1:
        h.append('<p class="tl-jump">Jump to: ' + " · ".join(
            f'<a href="#{slug_anchor(fmt)}">{esc(fmt)} ({len(rows)})</a>' for fmt, rows in groups.items()) + "</p>")
    for fmt, rows in groups.items():
        h.append(f'<h3 id="{slug_anchor(fmt)}">{esc(fmt)} <span class="tl-count-inline">{len(rows)}</span></h3>')
        h.append(timer_table(rows, pages, presets))
    h.append("</section>")
    h.append('<section class="card tl-how tl-section"><h2>How to use a timer from this page</h2>' + IMPORT_STEPS + "</section>")
    h.append(other_categories(cat_id, cats_meta, counts))
    h.append(safety(cat_id))
    h.append("</div>")
    return "\n".join(h) + "\n"


def slug_anchor(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def other_categories(current, cats_meta, counts) -> str:
    items = []
    for cid in CATEGORIES:
        if cid == current:
            continue
        items.append(f'<a class="tl-cat" href="{cat_url(cid)}"><strong>{esc(cats_meta[cid]["name"])}</strong>'
                     f'<span>{counts[cid]} timers</span></a>')
    return ('<nav class="tl-section" aria-label="Other timer categories"><h2>More free timers</h2>'
            f'<div class="tl-cats">{"".join(items)}</div></nav>')


def timer_page(t, cats_meta, family, pages, presets, related) -> str:
    cat_id = t["category"]
    cat_name = cats_meta[cat_id]["name"]
    url = timer_url(t)
    p, sts = presets[t["id"]]
    _, total = steps(p)
    noun = timer_noun(t)
    length = length_label(t["minutes"])
    title = f"{t['name']}: free {noun}"
    desc = (f"{t['name']} ({length}, {t['level'].lower()}): {t['description']} "
            f"See every interval and download it free for the Complete Interval Timer app.")
    nav, ld = breadcrumbs([("Home", "/"), ("Products", "/products/"), ("Complete Interval Timer", APP_URL),
                           ("Timer library", BASE), (cat_name, cat_url(cat_id)), (t["name"], url)])

    howto = {
        "@context": "https://schema.org", "@type": "HowTo", "name": t["name"],
        "description": t["description"], "totalTime": iso_duration(total),
        "step": [{"@type": "HowToStep", "position": i + 1, "name": st["name"], "text": step_plain(st)}
                 for i, st in enumerate(sts)],
    }
    tools = [e for e in t["equipment"] if e != "None"]
    if tools:
        howto["tool"] = [{"@type": "HowToTool", "name": e} for e in tools]

    h = [front_matter(title, desc, url), ld, json_ld(howto),
         f'<link rel="stylesheet" href="{BASE}timers.css">',
         '<div class="container timer-library tl-static">',
         '<section class="hero compact-hero">', nav,
         f"<h1>{esc(t['name'])}</h1>",
         f'<p class="lead">{esc(t["description"])}</p>',
         meta_chips(t),
         '<div class="store-actions">', download_link(t, label="Download timer"), store_badge(), "</div>",
         "</section>"]

    # Interval-by-interval breakdown.
    rows = [f'<tr><td>{clock(0)}</td><th scope="row">Get ready</th><td>{fmt_s(p["prepare"])}</td><td></td></tr>']
    for st in sts:
        rest = []
        if st["set_rest"]:
            rest.append(f"{fmt_s(st['set_rest'])} between sets")
        if st["rest_after"]:
            rest.append(f"{fmt_s(st['rest_after'])} after")
        rows.append(f'<tr><td>{clock(st["start"])}</td><th scope="row">{esc(st["name"])}</th>'
                    f'<td>{step_work_text(st)}</td><td>{esc(", ".join(rest))}</td></tr>')
    rows.append(f'<tr class="tl-total"><td>{clock(total)}</td><th scope="row">Finish</th>'
                f'<td colspan="2">Total {fmt_s(total)}</td></tr>')
    settings = [f"Get ready: {fmt_s(p['prepare'])}"]
    if any(st["set_rest"] for st in sts):
        settings.append(f"rest between sets: {fmt_s(p['restBetweenRepeats'])}")
    if len(sts) > 1:
        settings.append(f"rest between steps: {fmt_s(p['restBetweenSegments'])}" if p["restBetweenSegments"]
                        else "no rest between steps")
    settings.append("voice cues on" if p.get("enableVoiceAnnouncements") else "no voice, beeps only")
    h.append('<section class="card tl-section"><h2>Interval by interval</h2>'
             f'<p class="tl-muted">{len(sts)} step{"s" if len(sts) != 1 else ""}, {fmt_s(total)} in all. '
             f'{esc("; ".join(settings))}.</p>'
             '<div class="tl-table-wrap"><table class="tl-table tl-breakdown"><thead><tr><th scope="col">Starts</th>'
             '<th scope="col">Step</th><th scope="col">Work</th><th scope="col">Rest</th></tr></thead><tbody>'
             + "\n".join(rows) + "</tbody></table></div></section>")

    note = FORMAT_NOTES.get(t["format"], "")
    h.append('<section class="tl-section tl-two">'
             f'<div class="card"><h2>How to do it</h2><p>{esc(note)}</p>'
             f'<p>{esc(CATEGORY_TIP[cat_id])}</p></div>'
             f'<div class="card tl-how"><h2>Use it in the app</h2>{IMPORT_STEPS}</div></section>')

    if len(family) > 1:
        h.append(f'<section class="tl-section"><h2>Other versions of {esc(family_key(t["name"]))}</h2>')
        h.append(timer_table([f for f in family if f["id"] != t["id"]], pages, presets))
        h.append("</section>")

    if related:
        h.append(f'<section class="tl-section"><h2>More {esc(CATEGORIES[cat_id]["noun"])}</h2><ul class="tl-linklist">')
        for r in related:
            h.append(f'<li><a href="{timer_url(r)}">{esc(r["name"])}</a> <span>{esc(length_label(r["minutes"]))} · '
                     f'{esc(r["level"])}</span></li>')
        h.append(f'</ul><p><a class="text-link" href="{cat_url(cat_id)}">All {esc(cat_name)} timers -&gt;</a> '
                 f'<a class="text-link" href="{BASE}">Search all timers -&gt;</a></p></section>')
    h.append(safety(cat_id))
    h.append("</div>")
    return "\n".join(h) + "\n", title, desc


CATEGORY_TIP = {
    "hiit": "Warm up for a few minutes first, and choose the low-impact or beginner version if jumping or the pace is too much.",
    "strength": "Work at a steady, controlled pace for the whole work period, with a weight you could lift for a few more reps.",
    "core": "Keep your lower back comfortable and breathe through holds; swap any move that strains your back or neck.",
    "cardio": "Keep the easy parts truly easy, and repeat a session before moving on if it felt too hard.",
    "boxing": "Warm up first and wrap your hands for bag and pad work. The timer announces every round and rest.",
    "yoga": "Move slowly, never force a pose, and use blocks or cushions if they help. Look up any pose you do not know before you start.",
    "stretching": "Stretch to mild tension, never pain, and keep breathing slowly through every hold.",
    "gentle": "Go at your own pace and keep a chair or wall within reach for anything standing.",
    "mind": "Sit or lie comfortably, close your eyes if you like, and start with the shortest version before trying longer ones.",
    "focus": "Decide what you will work on before you start, and note distractions to deal with in the break.",
}


def index_block(cats_meta, timers, counts, popular_by_cat) -> str:
    total = len(timers)
    h = [MARK_START,
         '<section class="tl-section tl-collections" aria-labelledby="tl-collections-h">',
         f'<h2 id="tl-collections-h">Browse {total:,} timers by category</h2>',
         '<div class="tl-cats">']
    for cid in CATEGORIES:
        h.append(f'<a class="tl-cat" href="{cat_url(cid)}"><strong>{esc(cats_meta[cid]["name"])}</strong>'
                 f'<span>{counts[cid]} timers · {esc(cats_meta[cid]["description"])}</span></a>')
    h.append("</div></section>")
    h.append('<section class="tl-section tl-popular" aria-labelledby="tl-popular-h">'
             '<h2 id="tl-popular-h">Popular timers</h2><div class="tl-popular-grid">')
    for cid in CATEGORIES:
        h.append(f'<div><h3><a href="{cat_url(cid)}">{esc(cats_meta[cid]["name"])}</a></h3><ul class="tl-linklist">')
        for t in popular_by_cat[cid]:
            h.append(f'<li><a href="{timer_url(t)}">{esc(t["name"])}</a> <span>{esc(length_label(t["minutes"]))}</span></li>')
        h.append("</ul></div>")
    h.append("</div></section>")
    h.append(MARK_END)
    return "\n".join(h)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def write_if_changed(path: Path, text: str, written: set) -> bool:
    if "{%" in text.replace("{% comment %}", "") or re.search(r"\{\{(?! site\.url \}\})", text):
        sys.exit(f"Liquid-like text in generated page {path}; refusing to write it")
    written.add(path.resolve())
    data = text.encode("utf-8")
    if path.exists() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return True


def choose_pages(timers, by_id):
    """The ids that get their own page, and the order they are shown as popular."""
    pages = []
    missing = [i for i in CURATED if i not in by_id]
    for i in missing:
        print(f"warning: curated timer {i!r} is not in library.json; skipped", file=sys.stderr)
    pages.extend(i for i in CURATED if i in by_id)
    covered = {(by_id[i]["category"], family_key(by_id[i]["name"])) for i in pages}

    families = OrderedDict()
    for t in timers:
        families.setdefault((t["category"], family_key(t["name"])), []).append(t)
    for key, members in families.items():
        if key in covered:
            continue
        if key[0] not in FAMILY_CATEGORIES:
            continue
        # The version that ships in the app, else the one nearest the target length.
        target = FAMILY_TARGET_MINUTES.get(key[0], 15)
        pick = min(members, key=lambda m: (not m["inApp"], abs(m["minutes"] - target), m["minutes"]))
        pages.append(pick["id"])
        covered.add(key)
    return pages, families


def main():
    lib = json.loads((LIB_DIR / "library.json").read_text(encoding="utf-8"))
    cats_meta = {c["id"]: c for c in lib["categories"]}
    if set(cats_meta) != set(CATEGORIES):
        sys.exit(f"library.json categories {sorted(cats_meta)} do not match CATEGORIES {sorted(CATEGORIES)}")
    timers = lib["timers"]
    by_id = {t["id"]: t for t in timers}
    presets = {}
    for t in timers:
        p = load_preset(t["id"])
        sts, _ = steps(p)
        presets[t["id"]] = (p, sts)
    counts = {cid: sum(1 for t in timers if t["category"] == cid) for cid in CATEGORIES}

    page_ids, families = choose_pages(timers, by_id)
    pages = set(page_ids)
    popular_by_cat = {cid: [by_id[i] for i in page_ids if by_id[i]["category"] == cid] for cid in CATEGORIES}

    written: set = set()
    changed = 0
    titles = {}

    for cid in CATEGORIES:
        text = category_page(cid, cats_meta, timers, pages, presets, counts, popular_by_cat[cid])
        changed += write_if_changed(LIB_DIR / CATEGORIES[cid]["slug"] / "index.html", text, written)
        titles.setdefault(CATEGORIES[cid]["title"], []).append(cid)

    descs = {}
    for tid in page_ids:
        t = by_id[tid]
        family = families[(t["category"], family_key(t["name"]))]
        same_cat = [by_id[i] for i in page_ids if by_id[i]["category"] == t["category"] and i != tid
                    and family_key(by_id[i]["name"]) != family_key(t["name"])]
        # Same format first, then the rest of the category, in popularity order.
        related = ([r for r in same_cat if r["format"] == t["format"]] +
                   [r for r in same_cat if r["format"] != t["format"]])[:8]
        text, title, desc = timer_page(t, cats_meta, family, pages, presets, related)
        changed += write_if_changed(LIB_DIR / CATEGORIES[t["category"]]["slug"] / tid / "index.html", text, written)
        titles.setdefault(title, []).append(tid)
        descs.setdefault(desc, []).append(tid)

    dupes = {k: v for k, v in list(titles.items()) + list(descs.items()) if len(v) > 1}
    if dupes:
        sys.exit(f"duplicate titles or descriptions: {dupes}")

    # The library's main page: replace the generated block.
    index = LIB_DIR / "index.html"
    src = index.read_text(encoding="utf-8")
    start, end = src.find(MARK_START), src.find(MARK_END)
    if start < 0 or end < start:
        sys.exit(f"{index}: generated-block markers not found")
    new = src[:start] + index_block(cats_meta, timers, counts, {
        cid: v[:POPULAR_PER_CATEGORY] for cid, v in popular_by_cat.items()}) + src[end + len(MARK_END):]
    if new != src:
        index.write_text(new, encoding="utf-8", newline="\n")
        changed += 1

    # Remove pages this script made earlier that are no longer wanted.
    removed = 0
    for path in list(LIB_DIR.glob("*/index.html")) + list(LIB_DIR.glob("*/*/index.html")):
        if path.resolve() in written or path.parent.name == "files":
            continue
        head = path.read_text(encoding="utf-8", errors="replace")[:1000]
        if f"generated_by: {GENERATED_BY}" in head:
            path.unlink()
            removed += 1
            for d in (path.parent, path.parent.parent):
                if d != LIB_DIR and d.exists() and not any(d.iterdir()):
                    d.rmdir()

    print(f"{len(timers)} timers: {len(CATEGORIES)} category pages, {len(page_ids)} timer pages "
          f"({changed} files changed, {removed} stale pages removed)")
    for cid in CATEGORIES:
        print(f"  {CATEGORIES[cid]['slug']:22} {counts[cid]:4} timers, {len(popular_by_cat[cid]):3} pages")


if __name__ == "__main__":
    main()
