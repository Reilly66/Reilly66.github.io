"""Builds the site: python3 build.py writes index.html and projects/*.html."""
import re
from datetime import date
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
    return f'<div class="table-responsive"><table class="table table-sm"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def page(title, desc, body, up="", active="home", math=False, script=""):
    def nav(key, href, text):
        on = ' active" aria-current="page' if key == active else ""
        return f'<li class="nav-item"><a class="nav-link{on}" href="{up}{href}">{text}</a></li>'
    katex = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js" onload="renderMathInElement(document.body)"></script>""" if math else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
<link rel="stylesheet" href="{up}style.css">{katex}
</head>
<body>
<nav class="navbar navbar-expand border-bottom" aria-label="Main"><div class="container-lg flex-wrap">
<a class="navbar-brand" href="{up}index.html">Reilly Howlett</a>
<ul class="navbar-nav">{nav("home", "index.html", "Home")}{nav("projects", "projects/index.html", "Projects")}<li class="nav-item"><a class="nav-link" href="{up}cv/Reilly_Howlett_CV.pdf">CV</a></li></ul>
</div></nav>
{body}
<footer class="border-top"><div class="container-lg py-3 small text-body-secondary">Reilly Howlett, Cambridge, UK. Last updated {date.today():%B %Y}.</div></footer>
{script}</body>
</html>
"""


PROJECTS = [
    dict(
        script='<script src="../flow.js"></script>\n',
        slug="airfoil", role="Personal project, December 2026", title="Airfoil panel method", image="airfoil-streamlines",
        alt="Streamlines passing around a cambered airfoil at 8 degrees angle of attack",
        tools="Python, NumPy, Matplotlib, pytest",
        short="A 2D aerodynamics solver that predicts surface pressure and lift for any NACA 4-digit airfoil. With 200 panels the lift is within 0.13% of an exact solution.",
        lead="A 2D solver for ideal flow around airfoils. Given a NACA 4-digit code and an angle of attack, it returns the surface pressure, lift, pitching moment and flow field.",
        body=f"""
<section><h2>Method</h2>
<p>For inviscid, incompressible flow the velocity potential satisfies Laplace's equation. It is linear, so simple flows can be added together. The solver splits the surface into straight panels, gives each one a source strength and gives all of them one shared vortex strength (the Hess–Smith method).</p>
<p>That leaves N + 1 unknowns. N equations say that no air passes through any panel. The last is the <strong>Kutta condition</strong>: air leaves the trailing edge smoothly, so the speeds on the two panels that meet there are equal.</p>
<p>For unit chord and unit freestream speed, the surface pressure and lift follow from the tangential velocity and the total circulation:</p>\\[ C_p = 1 - V_t^2, \\qquad C_l = 2\\Gamma \\]
<p>The first version used sources alone. It reproduced the exact pressure on a cylinder, but gave almost no lift at any angle, because sources carry no circulation. Adding the vortex strength fixed that.</p></section>
<section><h2>Interactive version</h2>
<p>This is a JavaScript port of the solver, running in the page with 80 panels on a NACA 2412.</p>
<figure><canvas id="flow" role="img" aria-label="Streamlines around a NACA 2412 airfoil at the chosen angle of attack"></canvas>
<div class="d-flex flex-wrap align-items-center gap-3 mt-2"><label for="alpha">Angle of attack</label><input id="alpha" class="form-range" type="range" min="-6" max="12" step="0.5" value="6"><span><output id="alpha-out" for="alpha"></output>, C<sub>l</sub> = <output id="cl-out" for="alpha"></output></span></div>
<figcaption>Streamlines around a NACA 2412. The flow is inviscid, so the model does not stall.</figcaption></figure></section>
<section><h2>Results</h2>
{fig("airfoil-cp", "Surface pressure coefficient for two airfoils at 5 degrees", "Surface pressure for a symmetric and a cambered foil.")}
{table(["Check", "Theory", "Solver"], [["Lift slope, NACA 0001", "2π", "1.012 × 2π"], ["Lift slope, NACA 0012", "2π (zero thickness)", "1.10 × 2π"], ["Zero-lift angle, NACA 2412", "−2.08°", "−2.14°"], ["Moment at zero angle, NACA 2412", "−0.053", "−0.055"], ["Drag at 5°", "0", "within ±0.0002"]])}
<p>Lift is calculated twice, from circulation and by adding up the surface pressure. The two agree only as the panels are refined, which makes the comparison a useful error check.</p>
{fig("airfoil-convergence", "Lift error falling as the number of panels increases", "Error against a Kármán–Trefftz foil, whose lift is known exactly.")}</section>
<section><h2>Limitations</h2><ul>
<li>There is no boundary layer, so it cannot predict stall or real drag.</li>
<li>It applies only at low Mach numbers.</li>
<li>Pressure on the last panels at the trailing edge converges slowly.</li>
<li>All checks are against theory. It has not been compared with wind-tunnel data.</li></ul></section>"""),
    dict(
        slug="frame-fea", role="Personal project, 2026", title="2D frame finite element solver", image="fea-portal",
        alt="Portal frame model, its deflected shape and its bending moment diagram",
        tools="Python, NumPy, Matplotlib", repo=f"{GH}/2D-Frame-FEA",
        short="A finite element solver for plane frames using Euler&ndash;Bernoulli beam elements, checked against closed-form solutions.",
        lead="A structural solver for 2D frames, built to understand what commercial FEA packages do internally.",
        body=f"""
<section><h2>Method</h2>
<p>Each member combines a bar, which carries axial load, with an Euler–Bernoulli beam, which carries bending. Every node has three degrees of freedom: two displacements and a rotation. Each element's stiffness is rotated into global axes and added into one matrix.</p>
\\[ \\mathbf{{K}}\\,\\mathbf{{d}} = \\mathbf{{f}} \\]
<p>The solver partitions free and fixed degrees of freedom, solves for the displacements, then recovers reactions, internal forces, bending moments and stresses. It handles point loads, distributed loads and support settlement, and runs a first Euler buckling check.</p>
{fig("fea-portal", "Portal frame model, deflected shape and bending moment", "A fixed-base steel portal frame under a 4 kN/m distributed load and a 10 kN sideways load.")}</section>
<section><h2>Validation</h2>
{table(["Case", "Exact result", "Relative error"], [["Cantilever tip deflection", "PL³/3EI", "< 10⁻¹²"], ["Cantilever tip rotation", "PL²/2EI", "< 10⁻¹²"], ["Simply supported, central load", "PL³/48EI", "< 10⁻¹²"], ["Simply supported, distributed load", "5wL⁴/384EI", "< 10⁻¹²"]])}
<p>The solver also confirms that the stiffness matrix is symmetric, that rigid-body motion produces no force, and that every element and the whole structure are in equilibrium.</p></section>
<section><h2>Application</h2>
<p>I used the solver to check the member forces in the <a href="truss-bridge.html">aluminium truss bridge</a> from my first-year design course. It agrees with the method of joints to the precision of the hand calculation.</p></section>
<section><h2>Limitations</h2><ul>
<li>Linear elastic, with small displacements only.</li>
<li>Euler–Bernoulli beams ignore shear deformation, so short, deep members would come out too stiff.</li>
<li>The buckling check treats each member as pinned at both ends. It is a screening check, not a frame stability analysis.</li></ul></section>"""),
    dict(
        slug="truss-bridge", role="Part IA design course, team of two, 2025&ndash;26", title="Aluminium truss bridge", image="bridge",
        alt="The riveted aluminium truss bridge on a workshop bench",
        tools="Hand calculation, sheet and angle fabrication, finite elements",
        short="Design, manufacture and load test of a 1 m aluminium truss for a 7 kN load, with an analysis of why it failed early.",
        lead="The brief was to design and manufacture an aluminium bridge spanning 1 m and carrying a 7 kN load. Two of us designed it, then cut, drilled and riveted it in the workshop.",
        body=f"""
<section><h2>Design</h2>
<p>We chose a trapezoidal truss with a central vertical: two side trusses joined by cross-members, loaded through a plate at the bottom centre joint. Member forces came from the method of joints. Compression members were sized against Euler buckling and tension members against yield.</p>
{fig("bridge", "The riveted aluminium truss bridge on a workshop bench", "The finished bridge, with angle sections riveted to gusset plates.")}</section>
<section><h2>Member forces</h2>
<p>I later checked the hand calculation with my <a href="frame-fea.html">finite element solver</a>, giving the members negligible bending stiffness so that they behave as pin-jointed bars. The geometry is idealised from the bridge as built.</p>
{table(["Member", "Method of joints (kN)", "Finite elements (kN)"], [["AB, BC (bottom chord)", "+1.46", "+1.46"], ["AD, FC (end posts)", "−2.28", "−2.28"], ["DE, EF (top chord)", "−2.92", "−2.92"], ["DB, FB (diagonals)", "+2.28", "+2.28"], ["BE (vertical)", "0", "0"]])}
{fig("fea-truss", "Member forces in one side truss", "Forces in one side truss, in kN, carrying half the design load. Tension is positive.")}
<p>The top chord carries the largest compression, so it governs the buckling design.</p></section>
<section><h2>Load test</h2>
<p>The bridge carried very little load in testing, for two reasons:</p><ul>
<li>The plate that introduced the load buckled locally before the load reached the truss.</li>
<li>The bottom chord was made as two bars riveted together at the loaded joint, so they rotated about the rivets. It is a tension member and cannot buckle, so it should have been one continuous bar.</li></ul>
<p>The analysis covered the main members but not the joints or the load introduction, which is where the bridge failed.</p></section>"""),
    dict(
        slug="brake-disc", role="Personal project, September 2026", title="Transient brake disc thermal model", image="brake-temperatures",
        alt="Brake disc temperatures rising over ten laps and then cooling",
        tools="Python, NumPy, pytest",
        short="A finite-volume model of brake disc temperature through repeated stops, with convection, radiation and conduction into the hub.",
        lead="A finite-volume model that predicts the temperature of a brake disc over time for a given braking scenario and airflow, and where the heat goes.",
        body=f"""
<section><h2>Method</h2>
<p>The disc is divided into finite volumes, either through its thickness or along its radius. Each volume balances heat stored against heat conducted, convected and radiated.</p>
\\[ \\rho\\, c_p(T)\\, \\frac{{\\partial T}}{{\\partial t}} = \\nabla \\cdot \\big( k(T)\\, \\nabla T \\big) + \\dot q \\]<ul>
<li><strong>Time stepping:</strong> forward Euler, backward Euler or Crank–Nicolson.</li>
<li><strong>Linear solve:</strong> the Thomas algorithm, which exploits the tridiagonal matrix.</li>
<li><strong>Radiation:</strong> Newton iteration on the T⁴ term at every implicit step.</li>
<li><strong>Convection:</strong> published correlations for a rotating disc and for crossflow, blended together.</li></ul>
<p>The numerical methods are implemented in the project instead of being called from a solver library. SciPy appears only in the tests, as an independent reference.</p></section>
<section><h2>Results</h2>
{fig("brake-temperatures", "Disc and hub temperatures over ten laps", "Ten laps of a synthetic lap trace. The disc approaches a repeating cycle while the hub is still warming.")}
{fig("brake-heat", "Breakdown of heat flows from the disc", "Heat input, heat losses and the share lost by radiation over the same run.")}
<p>The peak temperature over the ten laps is 755 °C. At 50 km/h, radiation overtakes convection above about 538 °C. Over that run radiation carried away about 330 kJ, against 263 kJ by convection. In a single stop from 100 km/h, where the disc peaks at 185 °C, convection removes about five times as much as radiation.</p></section>
<section><h2>Verification</h2><p>The project has 95 automated tests. The main results are:</p><ul>
<li>Second-order accuracy in space against the exact solution for constant heat flux into a thick solid.</li>
<li>First-order accuracy in time for backward Euler and second-order for Crank–Nicolson, as theory predicts.</li>
<li>An energy balance that closes to round-off in both example runs.</li></ul></section>
<section><h2>Limitations</h2><ul>
<li>The geometry and vehicle are representative Formula Student values, not measurements, and the lap is synthetic.</li>
<li>The contact resistance between disc and hub is a placeholder with no data behind it.</li>
<li>It has not been compared with a real disc. A thermocouple test would be the next step.</li></ul></section>"""),
    dict(
        slug="drag-surrogate", role="Personal project, October 2026", title="Gaussian process model of sphere drag", image="gp-uncertainty",
        alt="Gaussian process fits to sphere drag with uncertainty bands",
        tools="Python, scikit-learn, NumPy",
        short="A Gaussian process fitted to 30 noisy samples of sphere drag over seven decades of Reynolds number, with a study of why it fails at the drag crisis.",
        lead="This project tests how well a Gaussian process can recover the drag curve of a sphere from 30 noisy measurements, and whether its uncertainty estimate is reliable where the fit is poor.",
        body=f"""
<section><h2>Data</h2>
<p>A sphere's drag coefficient falls smoothly over most Reynolds numbers, then drops about fourfold near Re = 3 × 10⁵ as the boundary layer turns turbulent. That is the drag crisis. The data comes from a published correlation (Morrison, 2013) with known noise added, so every prediction can be checked against the truth.</p></section>
<section><h2>Failure at the drag crisis</h2>
<p>A standard RBF kernel cut straight through the crisis, yet its 95% band still held 97% of the true curve. The learned noise explained why: 0.113, against the 0.05 that was actually added. The model was fitting the crisis as if it were measurement noise.</p>
<p>Refitting without the crisis points brought the learned noise back to 0.052. Removing the noise term from the original band cut its coverage of the crisis from 78% to 28%.</p>
{fig("gp-uncertainty", "Total and latent uncertainty with and without the crisis data", "Light band: total uncertainty. Dark band: uncertainty in the curve itself.")}</section>
<section><h2>Kernel comparison</h2>
{table(["Kernel", "Learned noise", "RMS error", "±2σ coverage of true curve"], [["Matérn 3/2", "0.063", "0.040", "97%"], ["Matérn 5/2", "0.110", "0.073", "88%"], ["RBF", "0.113", "0.083", "87%"], ["Rational quadratic", "0.113", "0.083", "87%"]])}
<p>Errors are in log₁₀ C<sub>D</sub>. Matérn 3/2 functions can be differentiated only once, so they can bend sharply. The cost is some false wiggle on the flat part of the curve.</p>
{fig("gp-kernels", "Four kernels fitted to the same data", "Only the Matérn 3/2 kernel follows the drop.")}</section>
<section><h2>Limitations</h2><ul>
<li>The results come from one random choice of 30 training points, so they need repeating over several.</li>
<li>All four kernels assume the same smoothness everywhere, which this curve does not have.</li>
<li>A natural next step is to model the difference from a physics-based baseline, so that the data only has to explain the crisis.</li></ul></section>"""),
    dict(
        slug="f1-predictor", role="Personal project, August 2026", title="Formula 1 race forecasting", image="f1-rps",
        alt="Forecast error of six models with confidence intervals",
        tools="Python, NumPy, pandas, scikit-learn", repo=f"{GH}/F1-Predictor",
        short="Probabilistic forecasts of finishing position, evaluated on ten race weekends. None of the models is shown to beat a baseline that uses the starting grid alone.",
        lead="A pipeline that turns timing data into the probability of each driver finishing in each position, with an evaluation against simple baselines and prediction-market prices.",
        body=f"""
<section><h2>Method</h2><ol>
<li><strong>Retirements:</strong> two logistic regressions, for mechanical failures and for incidents.</li>
<li><strong>Pace:</strong> two ranking models. Plackett–Luce treats a race as a series of choices from the remaining field. Thurstone gives each car a normally distributed performance.</li>
<li><strong>Simulation:</strong> 20,000 simulated finishing orders give a full table of probabilities, in which each driver and each position sums to 1.</li></ol></section>
<section><h2>Results</h2>
{fig("f1-rps", "Ranked probability score by model with 95 percent intervals", "Lower is better. The best model's lead over the grid is well inside the uncertainty.")}
<p>The best model scores 0.121 against 0.125 for the grid, a lead of 0.004 with a 95% interval from 0.010 better to 0.002 worse. That is not evidence of an improvement. A small neural network did clearly worse, which points to too little data and not too simple a model.</p>
{fig("f1-market", "Model win probability against market win probability", "Against prediction-market prices, the model spreads its probability too thinly. The market was clearly better.")}</section>
<section><h2>Evaluation method</h2><ul>
<li><strong>Data leakage:</strong> every feature uses only information timestamped before the session it predicts.</li>
<li><strong>Metric:</strong> finishing position is ordered, so the ranked probability score penalises a forecast by how far out it was.</li>
<li><strong>Uncertainty:</strong> intervals resample whole weekends, because twenty drivers in one race are not twenty independent results.</li></ul></section>
<section><h2>Limitations</h2><ul>
<li>Ten test weekends is a small sample.</li>
<li>The 2026 rules reset car performance, so older seasons say little about current pace.</li></ul></section>"""),
    dict(
        slug="flood-warning", role="Part IA coursework with a lab partner, Lent 2026", title="Flood warning software", image="flood-map",
        alt="Map of English towns coloured by river level relative to the normal range",
        tools="Python, NumPy, Bokeh, Environment Agency data",
        short="First-year coursework that reads live river levels from across England and ranks the towns most at risk of flooding.",
        lead="First-year computing coursework that reads live river levels from across England and ranks towns by their risk of flooding.",
        body=f"""
<section><h2>Method</h2><ul>
<li><strong>Clean:</strong> drop stations whose typical range is missing or inconsistent.</li>
<li><strong>Compare:</strong> scale each level by its station's typical range, so a small stream and the Thames can be compared.</li>
<li><strong>Trend:</strong> fit a polynomial to the last four days and use its gradient to see whether the river is rising.</li>
<li><strong>Rank:</strong> combine level and trend for each town, then standardise the scores so that unusual towns stand out.</li></ul>
{fig("flood-map", "River levels by town", "A snapshot made with the project's functions. It covers 1,763 towns and 2,202 stations on 28 December 2026, when 15 towns were above their typical range.")}</section>
<section><h2>Contributions</h2>
<p>The course supplied the starting framework, including the code that downloads the data. My lab partner and I each wrote our own version of the modules to the same interface, so the two could be combined. The work described here is mine. I wrote it in a functional style, building each step from maps, filters and sorts.</p></section>
<section><h2>Limitations</h2><ul>
<li>The weight given to the trend was chosen by judgement, not fitted to past floods.</li>
<li>A fourth-order polynomial is least reliable at the end of its range, which is where the gradient is taken.</li>
<li>It uses river levels only, with no rainfall or forecast. It is coursework, not a warning service.</li></ul></section>"""),
]


def listing(up=""):
    rows = "".join(f"""<div class="row project"><div class="col-sm-4 col-md-3"><a href="{up}projects/{p['slug']}.html" tabindex="-1" aria-hidden="true">{img(p['image'], p['alt'], up)}</a></div>
<div class="col-sm-8 col-md-9"><h3><a href="{up}projects/{p['slug']}.html">{p['title']}</a></h3><p>{p['short']}</p>
<p class="small text-body-secondary mb-0">{p['role']}. {p['tools']}{f' &middot; <a href="{p["repo"]}">Code</a>' if p.get("repo") else ""}</p></div></div>""" for p in PROJECTS)
    return rows


def index():
    body = f"""<div class="container-lg py-4 py-md-5"><div class="row g-4 g-lg-5">
<aside class="col-md-4 col-lg-3 profile"><h1>Reilly Howlett</h1>
<p>Engineering student<br>Trinity College, University of Cambridge</p>
<ul class="list-unstyled"><li><a href="mailto:{MAIL}">{MAIL}</a></li><li><a href="{GH}">GitHub</a></li><li><a href="{LINKEDIN}">LinkedIn</a></li><li><a href="cv/Reilly_Howlett_CV.pdf">Curriculum vitae (PDF)</a></li></ul></aside>
<main class="col-md-8 col-lg-9">
<p>I am a second-year undergraduate reading Engineering at Trinity College, Cambridge. My projects are mostly numerical models of structures, heat transfer and fluid flow, together with some statistical modelling.</p>
<p>I am also on the aerodynamics team at Full Blue Racing, the university's Formula Student team, where I am designing the car's carbon-fibre sidepods in SolidWorks. The next stage is CFD in Ansys on a simplified full-car model.</p>
<p>I am looking for research placements and engineering internships. Please get in touch by <a href="mailto:{MAIL}">email</a>.</p>
<h2>Projects</h2>{listing()}
<h2>Education</h2>
<dl class="row"><dt class="col-sm-3">2025&ndash;2029</dt><dd class="col-sm-9">BA/MEng Engineering, Trinity College, University of Cambridge. Junior Scholar; ranked 37th of 318 in first-year examinations.</dd>
<dt class="col-sm-3">2018&ndash;2025</dt><dd class="col-sm-9">The Boswells School. A-levels: Mathematics A*, Further Mathematics A*, Physics A*, History A.</dd></dl>
<h2>Awards</h2>
<dl class="row"><dt class="col-sm-3">2025</dt><dd class="col-sm-9">Top Gold, British Physics Olympiad Round 1</dd><dt class="col-sm-3">2023</dt><dd class="col-sm-9">Distinction, Oxford University Computing Challenge Round 2</dd></dl>
</main></div></div>"""
    return page("Reilly Howlett", "Reilly Howlett, engineering student at Trinity College, Cambridge. Projects in structures, heat transfer, aerodynamics and statistical modelling.", body)


def projects_index():
    return page("Projects | Reilly Howlett", "Engineering projects by Reilly Howlett.", f"""<main class="container-lg py-4 py-md-5"><h1>Projects</h1>{listing("../")}</main>""", "../", "projects")


def project(i):
    p = PROJECTS[i]
    count = iter(range(1, 99))
    text = re.sub("<figcaption>", lambda m: f"<figcaption><strong>Figure {next(count)}.</strong> ", p["body"])
    code = f' &middot; <a href="{p["repo"]}">Source code</a>' if p.get("repo") else ""
    body = f"""<main class="container-lg article py-4 py-md-5"><nav aria-label="Breadcrumb"><ol class="breadcrumb small"><li class="breadcrumb-item"><a href="index.html">Projects</a></li><li class="breadcrumb-item active" aria-current="page">{p['title']}</li></ol></nav>
<h1>{p['title']}</h1><p class="small text-body-secondary">{p['role']}<br>{p['tools']}{code}</p><p>{p['lead']}</p>{text}</main>"""
    return page(f"{p['title']} | Reilly Howlett", p["short"], body, "../", "projects", True, p.get("script", ""))


(ROOT / "projects").mkdir(exist_ok=True)
(ROOT / "index.html").write_text(index())
(ROOT / "projects/index.html").write_text(projects_index())
for i, p in enumerate(PROJECTS):
    (ROOT / f"projects/{p['slug']}.html").write_text(project(i))
