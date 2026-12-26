"""Draw the opening scene: a night market where each review rises as a paper lantern.

What it does: draws sky, hills, stalls, river and lanterns; the lanterns rise into five constellations.
Who calls it: tools/build_docs.py for the page and the README.
What it returns: a `Figure` without words except its title and its key.

    stalls light the lanterns -> lanterns rise on five paths -> one, two, three, four and five stars
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# random places stars and lanterns; a fixed seed keeps the drawing the same.
import random

# The engine checks and writes the drawing.
from figures import Figure

# From cold red for one star to warm gold for five.
GLOWS = ("#f87171", "#fb923c", "#f9a8d4", "#fcd34d", "#fff1a8")
# Height of the water line.
SHORE = 396


# A lantern is a paper bag with a flame and a few written lines.
def lantern(x: float, y: float, size: float, colour: str, delay: float) -> str:
    """Return one lantern with its glow."""
    # Dark ink on glowing paper.
    ink = 'stroke="#7c2d12" stroke-opacity=".55" fill="none"'
    # The written lines are the review.
    lines = "".join(f'<path d="M-6 {row}q3 -2 6 0t6 0" {ink}/>' for row in (-7, -2, 3))
    # The bag is wider on top, as real sky lanterns are.
    bag = f'<path d="M-11 -15Q0 -21 11 -15L8 13Q0 17 -8 13Z" fill="{colour}" fill-opacity=".9"/>'
    # The flame sits at the opening.
    flame = '<ellipse cy="11" rx="4.5" ry="6" fill="#fffbeb"/>'
    # The halo fades out; its gradient is defined in sky().
    halo = f'<circle r="46" fill="url(#hero-glow{GLOWS.index(colour)})"/>'
    # The outer group places it and the inner group floats, so both movements can live together.
    inner = f'<g class="float" style="animation-delay:-{delay:.1f}s">{halo}{bag}{flame}{lines}</g>'
    # Size and place.
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({size:g})">{inner}</g>'


# A constellation has as many stars as the rating.
def constellation(x: float, y: float, count: int, colour: str) -> str:
    """Return the stars of one rating, joined by thin lines."""
    # Offsets drawn by hand, so that the groups look like real constellations.
    shape = ((0, 0), (42, -26), (68, 16), (24, 44), (-28, 34))
    # Only as many as the rating.
    points = [(x + dx, y + dy) for dx, dy in shape[:count]]
    # The thin line between the stars; five stars close the shape.
    path = "M" + "L".join(f"{px:g} {py:g}" for px, py in points) + ("Z" if count == 5 else "")
    # The line lies under the stars.
    parts = [f'<path d="{path}" fill="none" stroke="{colour}" stroke-opacity=".5"/>']
    # Each star is a small four-pointed spark.
    for index, (px, py) in enumerate(points):
        # A soft light behind the spark.
        parts.append(f'<circle cx="{px:g}" cy="{py:g}" r="15" fill="{colour}" fill-opacity=".16"/>')
        # Eight short lines around the centre.
        spark = f"M{px:g} {py - 13:g}l3 10 10 3 -10 3 -3 10 -3 -10 -10 -3 10 -3z"
        # The delay moves the light along the shape.
        delay = f'class="twinkle" style="animation-delay:-{index * 0.7:.1f}s"'
        # The spark twinkles out of step with its neighbours.
        parts.append(f'<path {delay} d="{spark}" fill="{colour}"/>')
    # One text for the group.
    return "".join(parts)


# A stall with a striped roof, a warm counter and a seller.
def stall(x: float, width: float, colour: str) -> str:
    """Return one market stall that stands on the shore."""
    # The warm light of the inside.
    parts = [f'<rect x="{x + 6:g}" y="342" width="{width - 12:g}" height="54" fill="#fbbf24" fill-opacity=".22"/>']
    # Width of one stripe of the roof.
    step = width / 6
    # Six stripes in two tones.
    for index in range(6):
        # Every second stripe is pale.
        tone = colour if index % 2 == 0 else "#e7e5e4"
        # Each stripe ends in a half circle, like cloth.
        shape = f"M{x + index * step:.1f} 322h{step:.1f}v18a{step / 2:.1f} 7 0 0 1 -{step:.1f} 0z"
        # Night takes much of the light away.
        parts.append(f'<path d="{shape}" fill="{tone}" fill-opacity=".62"/>')
    # The counter hides the lower part of the light.
    parts.append(f'<rect x="{x:g}" y="374" width="{width:g}" height="22" rx="3" fill="#292018"/>')
    # Goods on the counter are small round lights.
    for index in range(int(width // 17)):
        # One colour after the other.
        glow = GLOWS[index % 5]
        # They stand on the edge of the counter.
        parts.append(f'<circle cx="{x + 14 + index * 15:g}" cy="371" r="4" fill="{glow}" fill-opacity=".8"/>')
    # The seller stands in the middle.
    middle = x + width / 2
    # Shoulders first, then the head.
    parts.append(f'<path d="M{middle - 9:g} 374c0-14 18-14 18 0z" fill="#1c1917"/>')
    # The head is a dark circle against the light.
    parts.append(f'<circle cx="{middle:g}" cy="357" r="5.5" fill="#1c1917"/>')
    # One text for the stall.
    return "".join(parts)


# Everything behind the market.
def sky(draw: random.Random) -> str:
    """Return the night sky and the hills."""
    # The names of the gradients start with "hero", because all figures share one page.
    blend = '<linearGradient id="hero-sky" x2="0" y2="1"><stop stop-color="#0b1030"/>'
    # Violet in the middle and a last red light at the horizon.
    blend += '<stop offset=".6" stop-color="#2a1b4a"/><stop offset="1" stop-color="#6b2d4f"/></linearGradient>'
    # The water mirrors the lights of the shore.
    blend += '<linearGradient id="hero-water" x2="0" y2="1"><stop stop-color="#5b2a48"/>'
    # Far from the shore the water is dark.
    blend += '<stop offset="1" stop-color="#0b1030"/></linearGradient>'
    # One soft light per colour, for the lanterns.
    for index, glow in enumerate(GLOWS):
        # Strong at the flame.
        blend += f'<radialGradient id="hero-glow{index}"><stop stop-color="{glow}" stop-opacity=".55"/>'
        # Nothing is left at the border.
        blend += f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
    # The sky fills the frame.
    parts = [f'<defs>{blend}</defs><rect width="760" height="{SHORE}" fill="url(#hero-sky)"/>']
    # Ninety small stars.
    for index in range(90):
        # Fewer and smaller than the constellations, so they stay in the background.
        place = f'cx="{draw.uniform(5, 755):.0f}" cy="{draw.uniform(4, 250):.0f}" r="{draw.uniform(0.4, 1.3):.1f}"'
        # One in three twinkles.
        light = ' class="twinkle"' if index % 3 == 0 else ""
        # Pale blue, as distant stars look.
        parts.append(f'<circle {place} fill="#e0e7ff" fill-opacity=".6"{light}/>')
    # Two lines of hills give depth.
    parts.append(f'<path d="M0 300Q90 236 190 282T390 262T580 286T760 250V{SHORE}H0z" fill="#1e1638"/>')
    # The near hills are darker.
    parts.append(f'<path d="M0 334Q120 286 250 322T500 312T760 316V{SHORE}H0z" fill="#150f29"/>')
    # One text for the background.
    return "".join(parts)


# The river repeats the lights of the shore.
def river(draw: random.Random) -> str:
    """Return the water with broken reflections."""
    # The water starts at the shore.
    parts = [f'<rect y="{SHORE}" width="760" height="64" fill="url(#hero-water)"/>']
    # Short strokes look like small waves.
    for index in range(46):
        # Place and length of the stroke.
        x, y, long = draw.uniform(10, 730), draw.uniform(SHORE + 6, SHORE + 58), draw.uniform(8, 30)
        # The colours of the lanterns.
        look = f'stroke="{GLOWS[index % 5]}" stroke-opacity=".45" stroke-width="2" stroke-linecap="round"'
        # The wave class makes them breathe slowly.
        move = f'class="wave" style="animation-delay:-{index * 0.3:.1f}s"'
        # A flat line is enough at this size.
        parts.append(f'<path {move} d="M{x:.0f} {y:.0f}h{long:.0f}" {look}/>')
    # One text for the river.
    return "".join(parts)


# A Bezier curve gives the smooth way of warm air.
def on_curve(part: float, ends: tuple[float, float, float, float]) -> float:
    """Return the place on a curve between 0 (start) and 1 (end), for one axis."""
    # The two ends and the two points that bend the curve.
    start, first, second, end = ends
    # The part of the way that is left.
    rest = 1 - part
    # The usual formula of a cubic curve.
    return rest**3 * start + 3 * rest**2 * part * first + 3 * rest * part**2 * second + part**3 * end


# The scene from back to front.
def market() -> Figure:
    """Draw the whole scene."""
    # The title is the finding of the case.
    title = "Every review rises like a lantern; when the light is weak, a person decides"
    # The key explains the picture for those who want it.
    how = "Each lantern is a review. It rises from the market to one of five constellations, from one star to five."
    # The description for people who do not see it.
    alt = "Paper lanterns rise from a night market by a river into five constellations with one to five stars."
    # Same width as all figures.
    figure = Figure("hero", title, "Opening scene", how, alt, 460)
    # The seed is fixed, so the drawing never changes.
    draw = random.Random(12)
    # Sky first, then everything in front of it.
    figure.raw(sky(draw))
    # Place of each constellation.
    places = ((56, 84), (170, 56), (306, 92), (462, 54), (636, 88))
    # Where the lanterns start on the shore.
    starts = (120, 250, 380, 520, 650)
    # One path, one constellation and three lanterns per rating.
    for index, ((x, y), start) in enumerate(zip(places, starts, strict=True)):
        # Colour of this rating.
        colour = GLOWS[index]
        # The stars of the rating.
        figure.raw(constellation(x, y, index + 1, colour))
        # The path bends to one side and back, as warm air does.
        across, upwards = (start, start - 60, x + 90, x + 16), (330, 270, 220, y + 48)
        # The three points after the start.
        bend = " ".join(f"{px} {py}" for px, py in zip(across[1:], upwards[1:], strict=True))
        # The same four points as an SVG path.
        path = f"M{across[0]} {upwards[0]}C{bend}"
        # The path is only a hint.
        look = f'stroke="{colour}" stroke-opacity=".22" stroke-dasharray="2 7"'
        # Thin and broken, so it does not compete with the lanterns.
        figure.raw(f'<path d="{path}" fill="none" {look}/>')
        # Three sparks climb each path, one after the other.
        for part in range(3):
            # Long and different times keep the scene quiet.
            time = f'dur="{13 + index * 1.7:.1f}s" begin="-{part * 4.6 + index:.1f}s" repeatCount="indefinite"'
            # The motion follows the path of the lanterns.
            motion = f'<animateMotion {time} path="{path}"/>'
            # The class "dot" lets the reader stop the motion.
            figure.raw(f'<circle class="dot" r="3.2" fill="{colour}">{motion}</circle>')
        # Six lanterns between the roofs and the stars.
        for step in range(6):
            # Share of the way, a little irregular.
            share = 0.06 + 0.15 * step + draw.uniform(-0.04, 0.04)
            # The wind spreads them to both sides.
            aside = on_curve(share, across) + draw.uniform(-44, 44)
            # Lanterns look smaller as they rise.
            size = 1.25 - 0.95 * share + draw.uniform(-0.12, 0.12)
            # Reviews of different stars rise together, so only half have the colour of their path.
            glow = colour if step % 2 else GLOWS[draw.randrange(5)]
            # Each floats at its own moment.
            figure.raw(lantern(min(max(aside, 34), 726), on_curve(share, upwards), size, glow, draw.uniform(0, 6)))
    # Left edge and width of the stalls.
    stalls = ((22, 118), (168, 104), (300, 132), (462, 104), (596, 136))
    # One cloth per stall: red, green, violet, amber and blue.
    cloths = ("#b91c1c", "#0f766e", "#7e22ce", "#b45309", "#1d4ed8")
    # Five stalls in front of the hills.
    for (left, width), cloth in zip(stalls, cloths, strict=True):
        # Each with its own cloth.
        figure.raw(stall(left, width, cloth))
    # A string of lights joins the stalls.
    line = "M10 318Q95 342 154 316T290 316T448 316T582 316T750 318"
    # Thin and grey, because the lanterns are the light of the scene.
    figure.raw(f'<path d="{line}" fill="none" stroke="#a8a29e" stroke-opacity=".6"/>')
    # The river closes the scene.
    figure.raw(river(draw))
    # Ready for the check.
    return figure
