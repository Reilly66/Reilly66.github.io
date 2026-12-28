"""Builds the site: python3 build.py writes index.html and projects/*.html."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).parent
GH = "https://github.com/Reilly66"
MAIL = "rjh274@cam.ac.uk"
LINKEDIN = "https://www.linkedin.com/in/reilly-howlett-09191b251/"


def img(name, alt, up="", lazy=True):
    w, h = Image.open(ROOT / f"img/{name}.webp").size
    return f'<img src="{up}img/{name}.webp" width="{w}" height="{h}" alt="{alt}"{" loading=lazy" if lazy else ""}>'


def fig(name, alt, caption):
    return f'<figure>{img(name, alt, "../")}<figcaption>{caption}</figcaption></figure>'


def table(head, rows):
    h = "".join(f"<th scope=col>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="scroll"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def page(title, desc, body, up=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%231b45c4'/%3E%3Cpath d='M4 18C6 10 16 10 28 20 18 20 8 23 4 18' fill='%23fff'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@650&family=Source+Sans+3:wght@400;600&display=swap">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<header class="top"><div class="wrap">
<nav aria-label="Main"><a class="name" href="{up}index.html">Reilly Howlett</a><a href="{up}index.html#projects">Projects</a><a href="{up}index.html#about">About</a><a href="{up}cv/Reilly_Howlett_CV.pdf">CV</a></nav>
{body}
<footer><div class="wrap"><span class="name">Reilly Howlett</span><a href="mailto:{MAIL}">{MAIL}</a><a href="{LINKEDIN}">LinkedIn</a><a href="{GH}">GitHub</a></div></footer>
</body>
</html>
"""


PROJECTS = [
    dict(
        slug="airfoil", title="Airfoil panel method", image="airfoil-streamlines",
        alt="Streamlines passing around a cambered airfoil at 8 degrees angle of attack",
        tools="Python, NumPy, Matplotlib, pytest",
        short="A 2D aerodynamics solver that predicts surface pressure and lift for any NACA 4-digit airfoil. Its lift is within 0.13% of an exact solution at 200 panels.",
        lead="A 2D solver for ideal flow around airfoils. Give it a NACA 4-digit code and an angle of attack, and it returns the surface pressure, lift, pitching moment and flow field.",
        facts=[("0.13%", "lift error against an exact solution, 200 panels"), ("1.012 × 2π", "lift slope of a 1% thick foil; thin-airfoil theory gives 2π"), ("16", "automated tests")],
        body=f"""
<section><h2>Method</h2>
<p>For inviscid, incompressible flow the velocity potential satisfies Laplace's equation. It is linear, so simple flows can be added together. The solver splits the surface into straight panels, gives each one a source strength and gives all of them one shared vortex strength (the Hess–Smith method).</p>
<p>That leaves N + 1 unknowns. N equations say that no air passes through any panel. The last is the <strong>Kutta condition</strong>: air leaves the trailing edge smoothly, so the speeds on the two panels that meet there are equal.</p>
<p class="eq">C<sub>p</sub> = 1 − V<sub>t</sub>², &nbsp; C<sub>l</sub> = 2Γ</p>
<p>The first version used sources alone. It reproduced the exact pressure on a cylinder, but gave almost no lift at any angle, because sources carry no circulation. Adding the vortex strength fixed that.</p></section>
<section><h2>Results</h2>
{fig("airfoil-cp", "Surface pressure coefficient for two airfoils at 5 degrees", "Surface pressure for a symmetric and a cambered foil.")}
{table(["Check", "Theory", "Solver"], [["Lift slope, NACA 0001", "2π", "1.012 × 2π"], ["Lift slope, NACA 0012", "2π (zero thickness)", "1.10 × 2π"], ["Zero-lift angle, NACA 2412", "−2.08°", "−2.14°"], ["Moment at zero angle, NACA 2412", "−0.053", "−0.055"], ["Drag at 5°", "0", "within ±0.0002"]])}
<p>Lift is calculated twice, from circulation and by adding up the surface pressure. The two agree only as the panels are refined, which makes the comparison a useful error check.</p>
{fig("airfoil-convergence", "Lift error falling as the number of panels increases", "Error against a Kármán–Trefftz foil, whose lift is known exactly.")}</section>
<section><h2>Limits</h2><ul>
<li>There is no boundary layer, so it cannot predict stall or real drag.</li>
<li>It applies only at low Mach numbers.</li>
<li>Pressure on the last panels at the trailing edge converges slowly.</li>
<li>All checks are against theory. It has not been compared with wind-tunnel data.</li></ul></section>"""),
    dict(
        slug="frame-fea", title="2D frame finite element solver", image="fea-portal",
        alt="Portal frame model, its deflected shape and its bending moment diagram",
        tools="Python, NumPy, Matplotlib", repo=f"{GH}/2D-Frame-FEA",
        short="A structural solver built from the stiffness matrix up, checked against closed-form beam theory, then used to analyse a truss bridge I designed and built.",
        lead="A structural solver for 2D frames, built to understand what commercial FEA packages do internally, then applied to a truss bridge from my first-year design course.",
        facts=[("< 10⁻¹²", "relative error against closed-form beam solutions"), ("3", "rigid-body modes correctly give zero force"), ("6 × 6", "element stiffness: axial plus bending")],
        body=f"""
<section><h2>Method</h2>
<p>Each member combines a bar, which carries axial load, with an Euler–Bernoulli beam, which carries bending. Every node has three degrees of freedom: two displacements and a rotation. Each element's stiffness is rotated into global axes and added into one matrix.</p>
<p class="eq">K d = f</p>
<p>The solver partitions free and fixed degrees of freedom, solves for the displacements, then recovers reactions, internal forces, bending moments and stresses. It handles point loads, distributed loads and support settlement, and runs a first Euler buckling check.</p>
{fig("fea-portal", "Portal frame model, deflected shape and bending moment", "A fixed-base steel portal frame under a 4 kN/m distributed load and a 10 kN sideways load.")}</section>
<section><h2>Checks</h2>
{table(["Case", "Exact result", "Relative error"], [["Cantilever tip deflection", "PL³/3EI", "< 10⁻¹²"], ["Cantilever tip rotation", "PL²/2EI", "< 10⁻¹²"], ["Simply supported, central load", "PL³/48EI", "< 10⁻¹²"], ["Simply supported, distributed load", "5wL⁴/384EI", "< 10⁻¹²"]])}
<p>The solver also confirms that the stiffness matrix is symmetric, that rigid-body motion produces no force, and that every element and the whole structure are in equilibrium.</p></section>
<section><h2>The bridge it was used on</h2>
<p>The brief for my first-year structural design course was an aluminium bridge spanning 1 m and carrying 7 kN. Two of us designed a trapezoidal truss, then cut, drilled and riveted it ourselves.</p>
{fig("bridge", "The riveted aluminium truss bridge on a workshop bench", "The finished bridge. The gusset plates join angle sections with rivets.")}
<p>Hand calculations by the method of joints match the solver to the precision shown. The top chord carries the largest compression, so it governs buckling.</p>
{fig("fea-truss", "Member forces in one side truss", "Member forces in kN for one side truss, carrying half the design load.")}
<h3>It carried very little load, and why</h3><ul>
<li>The plate that introduced the load buckled locally before the load reached the truss.</li>
<li>The bottom chord was two bars riveted together at the loaded joint, so they rotated about the rivets. It is a tension member and cannot buckle, so it should have been one continuous bar.</li></ul>
<p>The member forces were right. The joints and the load path were not. A structure is only as strong as its weakest load path, so those details need as much care as the main members.</p></section>
<section><h2>Limits</h2><ul>
<li>Linear elastic, with small displacements only.</li>
<li>Euler–Bernoulli beams ignore shear deformation, so short, deep members would come out too stiff.</li>
<li>The buckling check treats each member as pinned at both ends. It is a screening check, not a frame stability analysis.</li></ul></section>"""),
    dict(
        slug="brake-disc", title="Transient brake disc thermal model", image="brake-temperatures",
        alt="Brake disc temperatures rising over ten laps and then cooling",
        tools="Python, NumPy, pytest",
        short="A finite-volume model of brake disc temperature through repeated stops, with convection, radiation and conduction into the hub.",
        lead="How hot does a brake disc get over ten laps, and where does the heat go? This finite-volume model follows disc temperature through braking and cooling.",
        facts=[("755 °C", "peak temperature in the synthetic ten-lap case"), ("538 °C", "radiation overtakes convection above this at 50 km/h"), ("95", "automated tests")],
        body=f"""
<section><h2>Method</h2>
<p>The disc is divided into finite volumes, either through its thickness or along its radius. Each volume balances heat stored against heat conducted, convected and radiated.</p>
<p class="eq">ρ c<sub>p</sub>(T) ∂T/∂t = ∇·(k(T) ∇T) + sources − losses</p><ul>
<li><strong>Time stepping:</strong> forward Euler, backward Euler or Crank–Nicolson.</li>
<li><strong>Linear solve:</strong> the Thomas algorithm, which exploits the tridiagonal matrix.</li>
<li><strong>Radiation:</strong> Newton iteration on the T⁴ term at every implicit step.</li>
<li><strong>Convection:</strong> published correlations for a rotating disc and for crossflow, blended together.</li></ul>
<p>The numerical methods are implemented in the project instead of being called from a solver library. SciPy appears only in the tests, as an independent reference.</p></section>
<section><h2>Results</h2>
{fig("brake-temperatures", "Disc and hub temperatures over ten laps", "Ten laps of a synthetic lap trace. The disc approaches a repeating cycle while the hub is still warming.")}
{fig("brake-heat", "Breakdown of heat flows from the disc", "Where the heat goes. Radiation's share climbs with temperature until it is the largest loss.")}
<p>Over that run radiation carried away about 330 kJ, against 263 kJ by convection. In a single stop from 100 km/h, where the disc peaks at 185 °C, convection removes about five times as much as radiation.</p></section>
<section><h2>Checks</h2><ul>
<li>Second-order accuracy in space against the exact solution for constant heat flux into a thick solid.</li>
<li>First-order accuracy in time for backward Euler and second-order for Crank–Nicolson, as theory predicts.</li>
<li>An energy balance that closes to round-off in both example runs.</li></ul></section>
<section><h2>Limits</h2><ul>
<li>The geometry and vehicle are representative Formula Student values, not measurements, and the lap is synthetic.</li>
<li>The contact resistance between disc and hub is a placeholder with no data behind it.</li>
<li>It has not been compared with a real disc. A thermocouple test would be the next step.</li></ul></section>"""),
    dict(
        slug="drag-surrogate", title="Gaussian process model of sphere drag", image="gp-uncertainty",
        alt="Gaussian process fits to sphere drag with uncertainty bands",
        tools="Python, scikit-learn, NumPy",
        short="How well can a statistical model learn a drag curve from 30 noisy points, and does it know when it is wrong? A study of the drag crisis.",
        lead="How well can a Gaussian process recover a sphere's drag curve from 30 noisy measurements, and does it know where it fails?",
        facts=[("0.040", "RMS error in log₁₀ C<sub>D</sub>, best kernel (from 0.083)"), ("28%", "of the drag crisis inside the first model's true ±2σ band"), ("30", "training points over seven decades of Re")],
        body=f"""
<section><h2>The question</h2>
<p>A sphere's drag coefficient falls smoothly over most Reynolds numbers, then drops about fourfold near Re = 3 × 10⁵ as the boundary layer turns turbulent. That is the drag crisis. The data comes from a published correlation (Morrison, 2013) with known noise added, so every prediction can be checked against the truth.</p></section>
<section><h2>What went wrong first</h2>
<p>A standard RBF kernel cut straight through the crisis, yet its 95% band still held 97% of the true curve. The learned noise explained why: 0.113, against the 0.05 that was actually added. The model was treating physics as noise.</p>
<p>Refitting without the crisis points brought the learned noise back to 0.052. Removing the noise term from the original band cut its coverage of the crisis from 78% to 28%.</p>
{fig("gp-uncertainty", "Total and latent uncertainty with and without the crisis data", "Light band: total uncertainty. Dark band: uncertainty in the curve itself. The model is not unsure about the crisis, it is wrong about it.")}</section>
<section><h2>Choosing a better kernel</h2>
{table(["Kernel", "Learned noise", "RMS error", "±2σ coverage of true curve"], [["Matérn 3/2", "0.063", "0.040", "97%"], ["Matérn 5/2", "0.110", "0.073", "88%"], ["RBF", "0.113", "0.083", "87%"], ["Rational quadratic", "0.113", "0.083", "87%"]])}
<p>Errors are in log₁₀ C<sub>D</sub>. Matérn 3/2 functions can be differentiated only once, so they can bend sharply. The cost is some false wiggle on the flat part of the curve.</p>
{fig("gp-kernels", "Four kernels fitted to the same data", "Only the Matérn 3/2 kernel follows the drop.")}</section>
<section><h2>Limits</h2><ul>
<li>The results come from one random choice of 30 training points, so they need repeating over several.</li>
<li>All four kernels assume the same smoothness everywhere, which this curve does not have.</li>
<li>A natural next step is to model the difference from a physics-based baseline, so that the data only has to explain the crisis.</li></ul></section>"""),
    dict(
        slug="f1-predictor", title="Formula 1 race forecasting", image="f1-rps",
        alt="Forecast error of six models with confidence intervals",
        tools="Python, NumPy, pandas, scikit-learn", repo=f"{GH}/F1-Predictor",
        short="Probabilistic race forecasts, tested the way they would be used. The honest finding: none of the models demonstrably beats the starting grid.",
        lead="A pipeline that turns timing data into the probability of each driver finishing in each position, then tests whether those forecasts are any good.",
        facts=[("10", "race weekends, each predicted only from earlier data"), ("0.121", "ranked probability score, best model"), ("0.125", "the same score using the starting grid alone")],
        body=f"""
<section><h2>Method</h2><ol>
<li><strong>Retirements:</strong> two logistic regressions, for mechanical failures and for incidents.</li>
<li><strong>Pace:</strong> two ranking models. Plackett–Luce treats a race as a series of choices from the remaining field. Thurstone gives each car a normally distributed performance.</li>
<li><strong>Simulation:</strong> 20,000 simulated finishing orders give a full table of probabilities, in which each driver and each position sums to 1.</li></ol></section>
<section><h2>Results</h2>
{fig("f1-rps", "Ranked probability score by model with 95 percent intervals", "Lower is better. The best model's lead over the grid is well inside the uncertainty.")}
<p>The best model leads the grid by 0.004, with a 95% interval from 0.010 better to 0.002 worse. That is not evidence of an improvement. A small neural network did clearly worse, which points to too little data and not too simple a model.</p>
{fig("f1-market", "Model win probability against market win probability", "Against prediction-market prices, the model spreads its probability too thinly. The market was clearly better.")}</section>
<section><h2>Getting the test right</h2><ul>
<li><strong>No hindsight:</strong> every feature uses only information timestamped before the session it predicts.</li>
<li><strong>A score that suits the problem:</strong> finishing position is ordered, so the ranked probability score penalises a forecast by how far out it was.</li>
<li><strong>Honest uncertainty:</strong> intervals resample whole weekends, because twenty drivers in one race are not twenty independent results.</li></ul></section>
<section><h2>Limits</h2><ul>
<li>Ten test weekends is a small sample.</li>
<li>The 2026 rules reset car performance, so older seasons say little about current pace.</li></ul></section>"""),
    dict(
        slug="flood-warning", title="Flood warning software", image="flood-map",
        alt="Map of English towns coloured by river level relative to the normal range",
        tools="Python, NumPy, Bokeh, Environment Agency data",
        short="First-year coursework that reads live river levels from across England and ranks the towns most at risk of flooding.",
        lead="First-year computing coursework that reads live river levels from across England and ranks towns by their risk of flooding.",
        facts=[("2,202", "stations with usable readings on 28 December 2026"), ("1,763", "towns ranked"), ("15", "towns above their typical range that day")],
        body=f"""
<section><h2>Method</h2><ul>
<li><strong>Clean:</strong> drop stations whose typical range is missing or inconsistent.</li>
<li><strong>Compare:</strong> scale each level by its station's typical range, so a small stream and the Thames can be compared.</li>
<li><strong>Trend:</strong> fit a polynomial to the last four days and use its gradient to see whether the river is rising.</li>
<li><strong>Rank:</strong> combine level and trend for each town, then standardise the scores so that unusual towns stand out.</li></ul>
{fig("flood-map", "River levels by town", "A snapshot made with the project's functions. Colour shows how far each town's average level is above the top of its typical range.")}</section>
<section><h2>Who did what</h2>
<p>The course supplied the starting framework, including the code that downloads the data. My lab partner and I each wrote our own version of the modules to the same interface, so the two could be combined. The work described here is mine. I wrote it in a functional style, building each step from maps, filters and sorts.</p></section>
<section><h2>Limits</h2><ul>
<li>The weight given to the trend was chosen by judgement, not fitted to past floods.</li>
<li>A fourth-order polynomial is least reliable at the end of its range, which is where the gradient is taken.</li>
<li>It uses river levels only, with no rainfall or forecast. It is coursework, not a warning service.</li></ul></section>"""),
]


def index():
    items = "".join(f"""<article class="item"><div><h3><a href="projects/{p['slug']}.html">{p['title']}</a></h3>
<p>{p['short']}</p><p class="tools">{p['tools']}</p><a href="projects/{p['slug']}.html">Read about the {p['title'][0].lower() + p['title'][1:] if not p['title'].startswith(('2D', 'Formula', 'Gaussian')) else p['title']}</a></div>
<a href="projects/{p['slug']}.html" tabindex="-1" aria-hidden="true">{img(p['image'], p['alt'])}</a></article>""" for p in PROJECTS)
    body = f"""<div class="hero"><h1>Engineering models, checked against theory</h1>
<p>I'm a second-year engineer at Trinity College, Cambridge. I build simulation and data tools for structures, heat transfer and aerodynamics, and I like to know how wrong they are.</p>
<div class="links"><a class="main" href="#projects">See the projects</a><a href="cv/Reilly_Howlett_CV.pdf">Download CV (PDF)</a><a href="{GH}">GitHub</a></div></div></div>
<canvas id="flow" role="img" aria-label="Streamlines around a NACA 2412 airfoil, recalculated as the angle of attack changes"></canvas>
<div class="wrap dial"><label for="alpha">Angle of attack <input id="alpha" type="range" min="-6" max="12" step="0.5" value="6"></label><b id="alpha-out">6.0°</b><label>Lift coefficient <b id="cl-out"></b></label><span>Solved live in your browser with my <a href="projects/airfoil.html">panel method</a>. Ideal flow, so it never stalls.</span></div></header>
<main>
<section id="projects"><div class="wrap"><h2>Projects</h2>{items}</div></section>
<section class="wash"><div class="wrap two"><div><h2>Current work: Formula Student</h2>
<p>I'm on the aerodynamics team at Full Blue Racing, Cambridge's Formula Student team. I'm designing the car's carbon-fibre sidepods in SolidWorks, shaping the airflow to the rear of the car within tight packaging limits. The next step is CFD in Ansys on a simplified full-car model.</p></div>
<div><h2>What I'm looking for</h2><p>Research placements and engineering internships. The best way to reach me is <a href="mailto:{MAIL}">{MAIL}</a>.</p></div></div></section>
<section id="about"><div class="wrap"><h2>About</h2><div class="two">
<div><h3>Education</h3><p>BA/MEng Engineering, Trinity College, University of Cambridge, 2025 to 2029. Ranked 37th of 318 in first-year examinations and elected a Junior Scholar.</p><p>A-levels: A* in Mathematics, Further Mathematics and Physics, A in History.</p></div>
<div><h3>Awards</h3><p>Top Gold, British Physics Olympiad Round 1, 2025.</p><p>Distinction, Oxford University Computing Challenge Round 2, 2023.</p></div>
<div><h3>Skills</h3><p>Python (NumPy, pandas, scikit-learn, Matplotlib), numerical methods, finite elements, SolidWorks, Ansys CFD, Git and LaTeX.</p></div>
<div><h3>Outside engineering</h3><p>I founded the Trinity College Poker Society and run its weekly tournaments and finances. In summer 2025 I was promoted to bar manager at a wedding venue, leading a team of three to five.</p></div></div></div></section>
</main>
<script src="flow.js"></script>"""
    return page("Reilly Howlett, engineering portfolio", "Engineering portfolio of Reilly Howlett, Cambridge: finite elements, heat transfer, aerodynamics and statistical modelling.", body)


def project(i):
    p, nxt = PROJECTS[i], PROJECTS[(i + 1) % len(PROJECTS)]
    facts = "".join(f'<div><span class="big">{a}</span>{b}</div>' for a, b in p["facts"])
    code = f'<a href="{p["repo"]}">View the code on GitHub</a>' if p.get("repo") else f'<a href="mailto:{MAIL}">Ask me for the code</a>'
    body = f"""<div class="page"><h1>{p['title']}</h1><p>{p['lead']}</p></div></div></header>
<main class="wrap body"><div class="facts">{facts}</div><p class="tools">{p['tools']}. {code}</p>{p['body']}
<div class="next"><a href="../index.html#projects">All projects</a><a href="{nxt['slug']}.html">Next: {nxt['title']}</a></div></main>"""
    return page(f"{p['title']}, Reilly Howlett", p["short"], body, "../")


(ROOT / "projects").mkdir(exist_ok=True)
(ROOT / "index.html").write_text(index())
for i, p in enumerate(PROJECTS):
    (ROOT / f"projects/{p['slug']}.html").write_text(project(i))
