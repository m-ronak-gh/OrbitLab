import json
from ..models.demo import Demo
from ..extensions import db

# All 11 verified physics configs moved from app.py
DEMO_CONFIGS = {
    'solar_system': {
        'title': 'Inner Solar System',
        'scenario': 'nbody',
        'description': 'Sun + four inner planets with realistic mass ratios and velocities. Watch how orbital periods scale with distance — Kepler\'s Third Law in action.',
        'difficulty': 'beginner',
        'concepts': ['keplers_laws', 'orbital_mechanics'],
        'learning_points': [
            'Orbital period grows with distance (T² ∝ a³)',
            'Inner planets move faster than outer ones',
            'The Sun barely moves — it\'s ~330,000× Earth\'s mass',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'Sun',     'x': 0,   'y': 0, 'vx': 0, 'vy': 0,     'mass': 1000, 'color': '#FDB813', 'radius': 18},
            {'name': 'Mercury', 'x': 80,  'y': 0, 'vx': 0, 'vy': 35.4,  'mass': 1,    'color': '#B5B5B5', 'radius': 3},
            {'name': 'Venus',   'x': 130, 'y': 0, 'vx': 0, 'vy': 27.8,  'mass': 4,    'color': '#E8C07A', 'radius': 5},
            {'name': 'Earth',   'x': 180, 'y': 0, 'vx': 0, 'vy': 23.6,  'mass': 4,    'color': '#4FC3F7', 'radius': 5},
            {'name': 'Mars',    'x': 240, 'y': 0, 'vx': 0, 'vy': 20.41, 'mass': 2,    'color': '#EF5350', 'radius': 4},
        ],
    },
    'binary_star': {
        'title': 'Binary Star System',
        'scenario': '2body',
        'description': 'Two equal-mass stars in a stable mutual orbit around their shared center of mass (the barycenter). Over half of all star systems in the Milky Way are binary or multiple.',
        'difficulty': 'beginner',
        'concepts': ['two_body'],
        'learning_points': [
            'Both stars orbit their common center of mass',
            'Equal masses → symmetric orbit',
            'Center of mass (barycenter) stays fixed',
        ],
        'G': 100, 'softening': 1.0,
        'bodies': [
            {'name': 'Star A', 'x': -80, 'y': 0, 'vx': 0, 'vy': -7.906, 'mass': 200, 'color': '#FFD54F', 'radius': 12},
            {'name': 'Star B', 'x':  80, 'y': 0, 'vx': 0, 'vy':  7.906, 'mass': 200, 'color': '#FF7043', 'radius': 12},
        ],
    },
    'unequal_binary': {
        'title': 'Star + Planet System',
        'scenario': '2body',
        'description': 'A massive star with a much lighter planet. The star barely moves — the planet does almost all the orbiting. This approximates our own Solar System.',
        'difficulty': 'beginner',
        'concepts': ['two_body', 'keplers_laws'],
        'learning_points': [
            'Heavy body barely moves',
            'Light body has a nearly circular orbit',
            'This is why we say \'planets orbit the Sun\'',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'Star',   'x': 5,    'y': 0, 'vx': 0, 'vy':  0.056, 'mass': 800, 'color': '#FFD54F', 'radius': 14},
            {'name': 'Planet', 'x': -155, 'y': 0, 'vx': 0, 'vy': -22.36, 'mass': 2,   'color': '#4FC3F7', 'radius': 5},
        ],
    },
    'figure_eight': {
        'title': 'Figure-Eight Choreography',
        'scenario': '3body',
        'description': 'The remarkable Chenciner–Montgomery solution (2000): three equal masses chasing each other along a figure-eight. Stable under small perturbations — one of only a handful of known periodic 3-body solutions.',
        'difficulty': 'intermediate',
        'concepts': ['three_body'],
        'learning_points': [
            'One of few exact periodic solutions to the 3-body problem',
            'All three bodies follow the same figure-8 path',
            'Sensitive to initial conditions — try changing a velocity slightly',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'α', 'x': -97.0, 'y':  24.3, 'vx':  4.662, 'vy':  4.324, 'mass': 100, 'color': '#CE93D8', 'radius': 8},
            {'name': 'β', 'x':   0.0, 'y':   0.0, 'vx': -9.324, 'vy': -8.647, 'mass': 100, 'color': '#80DEEA', 'radius': 8},
            {'name': 'γ', 'x':  97.0, 'y': -24.3, 'vx':  4.662, 'vy':  4.324, 'mass': 100, 'color': '#A5D6A7', 'radius': 8},
        ],
    },
    'lagrange_trojan': {
        'title': 'Lagrange L4/L5 Trojans',
        'scenario': 'nbody',
        'description': 'A planet shares its orbit with two smaller bodies trapped at the L4 and L5 Lagrange points — forming equilateral triangles with the star. Jupiter has over 7,000 Trojan asteroids this way.',
        'difficulty': 'intermediate',
        'concepts': ['lagrange_points', 'keplers_laws'],
        'learning_points': [
            'L4 and L5 are stable equilibria 60° ahead/behind the planet',
            'Trojan asteroids oscillate around these points (libration)',
            'The system must maintain a mass ratio: dominant body ≫ planet',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'Star',       'x': 0,   'y':      0, 'vx':      0, 'vy':   0,  'mass': 1000, 'color': '#FDB813', 'radius': 16},
            {'name': 'Planet',     'x': 180, 'y':      0, 'vx':      0, 'vy':  23.6,'mass': 5,    'color': '#4FC3F7', 'radius': 5},
            {'name': 'Trojan L4',  'x': 90,  'y':  155.88,'vx': -20.43, 'vy':  11.8,'mass': 1,    'color': '#81C784', 'radius': 4},
            {'name': 'Trojan L5',  'x': 90,  'y': -155.88,'vx':  20.43, 'vy':  11.8,'mass': 1,    'color': '#FFB74D', 'radius': 4},
        ],
    },
    'hyperbolic_flyby': {
        'title': 'Gravitational Slingshot',
        'scenario': '2body',
        'description': 'A lightweight probe approaches a massive planet on a hyperbolic trajectory. It gains kinetic energy from the planet\'s gravity well and escapes faster than it arrived — the same mechanism used by Voyager 1 & 2.',
        'difficulty': 'beginner',
        'concepts': ['escape_velocity', 'two_body'],
        'learning_points': [
            'Total energy is positive → hyperbolic (escape) orbit',
            'Probe gains speed from the planet\'s gravity',
            'The planet loses a tiny amount of momentum to the probe',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'Planet', 'x': 0,    'y':  0,  'vx': 0,  'vy': 0, 'mass': 500, 'color': '#CE93D8', 'radius': 12},
            {'name': 'Probe',  'x': -300, 'y': -60, 'vx': 28, 'vy': 4, 'mass': 0.1, 'color': '#80DEEA', 'radius': 3},
        ],
    },
    'chaotic_three': {
        'title': 'Stellar Scattering',
        'scenario': '3body',
        'description': 'A stable binary star system is disrupted by an equal-mass intruder on a hyperbolic trajectory. Watch a gravitational exchange reaction: the intruder captures one star into a new binary while ejecting the other.',
        'difficulty': 'advanced',
        'concepts': ['three_body', 'two_body'],
        'learning_points': [
            'Binary + intruder → new binary + ejected star (exchange reaction)',
            'The outcome is chaotic: 1-unit change in impact parameter gives different exchange',
            'This is how black holes acquire companions in dense stellar clusters',
        ],
        'G': 100, 'softening': 1.0,
        'bodies': [
            {'name': 'Star A',   'x': -60,  'y':  0, 'vx': 0,    'vy': -9.129, 'mass': 200, 'color': '#FFD54F', 'radius': 9},
            {'name': 'Star B',   'x':  60,  'y':  0, 'vx': 0,    'vy':  9.129, 'mass': 200, 'color': '#FF7043', 'radius': 9},
            {'name': 'Intruder', 'x': -350, 'y': 30, 'vx': 18.0, 'vy':  0.5,   'mass': 200, 'color': '#CE93D8', 'radius': 9},
        ],
    },
    'hohmann_transfer': {
        'title': 'Hohmann Transfer Orbit',
        'scenario': 'nbody',
        'description': 'The most fuel-efficient path between two circular orbits: two engine burns create an elliptical transfer orbit. Every mission from LEO to the Moon or Mars uses this technique.',
        'difficulty': 'advanced',
        'concepts': ['hohmann', 'vis_viva', 'keplers_laws'],
        'learning_points': [
            'Transfer ellipse is tangent to both circular orbits',
            'Two burns needed: departure (periapsis) and arrival (apoapsis)',
            'Faster paths to Mars exist but cost more fuel (vis-viva tradeoff)',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'Earth',   'x':   0, 'y': 0, 'vx': 0, 'vy': 0,     'mass': 600, 'color': '#4FC3F7', 'radius': 10},
            {'name': 'LEO Sat', 'x': 100, 'y': 0, 'vx': 0, 'vy': 24.49, 'mass': 0.5, 'color': '#A5D6A7', 'radius': 3},
            {'name': 'GEO Sat', 'x': 265, 'y': 0, 'vx': 0, 'vy': 15.05, 'mass': 0.5, 'color': '#FFB74D', 'radius': 3},
        ],
    },
    'double_binary': {
        'title': 'Double Binary (2+2 Quadruple)',
        'scenario': 'nbody',
        'description': 'Two binary star pairs orbiting each other — a hierarchical quadruple system. Alpha Centauri A/B is one such system.',
        'difficulty': 'intermediate',
        'concepts': ['two_body'],
        'learning_points': [
            'Hierarchical stability: inner binaries are tight, outer orbit is wide',
            'Each pair obeys its own two-body orbital mechanics independently',
            'The system is stable because the outer period >> inner period',
        ],
        'G': 100, 'softening': 1.0,
        'bodies': [
            {'name': 'Aa', 'x': -220, 'y': 0, 'vx': 0, 'vy': -18.634, 'mass': 200, 'color': '#FFD54F', 'radius': 9},
            {'name': 'Ab', 'x': -140, 'y': 0, 'vx': 0, 'vy':   3.727, 'mass': 200, 'color': '#FFA726', 'radius': 9},
            {'name': 'Ba', 'x':  140, 'y': 0, 'vx': 0, 'vy':  -3.727, 'mass': 200, 'color': '#4FC3F7', 'radius': 9},
            {'name': 'Bb', 'x':  220, 'y': 0, 'vx': 0, 'vy':  18.634, 'mass': 200, 'color': '#29B6F6', 'radius': 9},
        ],
    },
    'laplace_resonance': {
        'title': 'Laplace Resonance (1:2:4)',
        'scenario': 'nbody',
        'description': 'Three planets locked in a 1:2:4 orbital resonance — the same relationship as Jupiter\'s moons Io, Europa, and Ganymede.',
        'difficulty': 'intermediate',
        'concepts': ['keplers_laws', 'orbital_mechanics'],
        'learning_points': [
            'Period ratio 1:2:4 requires semi-major axis ratio 1 : 2^(2/3) : 4^(2/3)',
            'Resonances lock conjunction angles, preventing close encounters',
            'Io\'s internal heating by tidal forces is a direct consequence of this resonance',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'Star',     'x':    0, 'y': 0, 'vx': 0, 'vy':   0.0,  'mass': 1000, 'color': '#FDB813', 'radius': 16},
            {'name': 'Io',       'x':   80, 'y': 0, 'vx': 0, 'vy':  35.36, 'mass': 3,    'color': '#FFD54F', 'radius': 4},
            {'name': 'Europa',   'x': -127, 'y': 0, 'vx': 0, 'vy': -28.06, 'mass': 5,    'color': '#A5D6A7', 'radius': 4},
            {'name': 'Ganymede', 'x':  202, 'y': 0, 'vx': 0, 'vy':  22.27, 'mass': 4,    'color': '#80DEEA', 'radius': 5},
        ],
    },
    'eccentric_comet': {
        'title': 'Halley-Style Comet (e = 0.85)',
        'scenario': '2body',
        'description': 'A comet on a highly eccentric orbit (e = 0.85) around a star. It falls inward from the far reaches of the system, whips around the star at high speed, then swings back out.',
        'difficulty': 'beginner',
        'concepts': ['keplers_laws', 'vis_viva', 'escape_velocity'],
        'learning_points': [
            'Speed at periapsis: v² = GM(2/r_p − 1/a) — fast near the star',
            'Speed at apoapsis: v² = GM(2/r_a − 1/a) — very slow far out',
            'Angular momentum conservation: r × v = constant throughout',
        ],
        'G': 100, 'softening': 0.5,
        'bodies': [
            {'name': 'Star',  'x':  0, 'y': 0, 'vx': 0, 'vy':  0,      'mass': 800, 'color': '#FDB813', 'radius': 14},
            {'name': 'Comet', 'x': 50, 'y': 0, 'vx': 0, 'vy': 54.406,  'mass': 0.1, 'color': '#E0E0E0', 'radius': 3},
        ],
    },
}


def seed_demos():
    """Insert all demo configs into the DB if the table is empty."""
    if Demo.query.count() > 0:
        return  # Already seeded

    keys = list(DEMO_CONFIGS.keys())
    for idx, key in enumerate(keys):
        d = DEMO_CONFIGS[key]
        demo = Demo(
            key             = key,
            title           = d['title'],
            description     = d.get('description', ''),
            scenario        = d.get('scenario', 'custom'),
            difficulty      = d.get('difficulty', 'beginner'),
            concepts        = json.dumps(d.get('concepts', [])),
            learning_points = json.dumps(d.get('learning_points', [])),
            config_json     = json.dumps({
                'G':         d['G'],
                'softening': d['softening'],
                'bodies':    d['bodies'],
            }),
            is_published = True,
            sort_order   = idx,
        )
        db.session.add(demo)
    db.session.commit()
    print(f'[seed_demos] Seeded {len(DEMO_CONFIGS)} demo configs.')
