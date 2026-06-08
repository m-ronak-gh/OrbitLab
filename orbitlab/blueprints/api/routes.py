import json
import math
from flask import request, jsonify, abort
from flask_login import login_required, current_user
from ...extensions import db
from ...models.simulation import Simulation
from ...models.demo import Demo
from ...services.wiki import fetch_wiki_summary
from . import api_bp


# ── Simulations ──────────────────────────────────────────────

@api_bp.route('/simulations', methods=['POST'])
@login_required
def save_simulation():
    data   = request.get_json(force=True)
    sim_id = data.get('id')

    if sim_id:
        sim = Simulation.query.get_or_404(sim_id)
        if sim.user_id != current_user.id:
            abort(403)
        sim.title       = data.get('title', sim.title)
        sim.description = data.get('description', sim.description)
        sim.config_json = json.dumps(data.get('config', {}))
        sim.is_public   = data.get('is_public', sim.is_public)
        sim.scenario    = data.get('scenario', sim.scenario)
        db.session.commit()
        return jsonify({'status': 'updated', 'id': sim.id})

    sim = Simulation(
        title          = data.get('title', 'Untitled System'),
        description    = data.get('description', ''),
        scenario       = data.get('scenario', 'custom'),
        config_json    = json.dumps(data.get('config', {})),
        is_public      = data.get('is_public', True),
        user_id        = current_user.id,
        source_demo_id = data.get('source_demo_id'),
    )
    db.session.add(sim)
    db.session.commit()
    return jsonify({'status': 'created', 'id': sim.id})


@api_bp.route('/simulations/<int:sim_id>')
def get_simulation(sim_id):
    sim = Simulation.query.get_or_404(sim_id)
    if not sim.is_public and (
            not current_user.is_authenticated or
            current_user.id != sim.user_id):
        abort(403)
    return jsonify({
        'id':          sim.id,
        'title':       sim.title,
        'description': sim.description,
        'scenario':    sim.scenario,
        'config':      json.loads(sim.config_json),
        'author':      sim.author.username,
    })


@api_bp.route('/simulations/<int:sim_id>/fork', methods=['POST'])
@login_required
def fork_simulation(sim_id):
    orig = Simulation.query.get_or_404(sim_id)
    if not orig.is_public:
        abort(403)
    fork = Simulation(
        title       = f'{orig.title} (fork)',
        description = orig.description,
        scenario    = orig.scenario,
        config_json = orig.config_json,
        is_public   = False,
        user_id     = current_user.id,
    )
    orig.fork_count += 1
    db.session.add(fork)
    db.session.commit()
    return jsonify({'id': fork.id})


@api_bp.route('/simulations/<int:sim_id>/delete', methods=['POST'])
@login_required
def delete_simulation(sim_id):
    sim = Simulation.query.get_or_404(sim_id)
    if sim.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    db.session.delete(sim)
    db.session.commit()
    return jsonify({'status': 'deleted'})


# ── Demos ─────────────────────────────────────────────────────

@api_bp.route('/demos')
def get_all_demos():
    demos = (Demo.query
             .filter_by(is_published=True)
             .order_by(Demo.sort_order)
             .all())
    result = []
    for d in demos:
        cfg = json.loads(d.config_json)
        result.append({
            'key':         d.key,
            'title':       d.title,
            'description': d.description,
            'scenario':    d.scenario,
            'difficulty':  d.difficulty,
            'concepts':    json.loads(d.concepts or '[]'),
            'config':      cfg,
        })
    return jsonify(result)


@api_bp.route('/demos/<key>')
def get_demo(key):
    demo = Demo.query.filter_by(key=key, is_published=True).first_or_404()
    cfg = json.loads(demo.config_json)
    return jsonify({
        'key':            demo.key,
        'title':          demo.title,
        'description':    demo.description,
        'scenario':       demo.scenario,
        'difficulty':     demo.difficulty,
        'concepts':       json.loads(demo.concepts or '[]'),
        'learning_points': json.loads(demo.learning_points or '[]'),
        'config':         cfg,
    })


@api_bp.route('/demos/validate', methods=['POST'])
def validate_config():
    """Parse a config JSON and return physics diagnostics (energy, bound status)."""
    raw = request.get_data(as_text=True)
    try:
        cfg = json.loads(raw)
    except json.JSONDecodeError as e:
        return jsonify({'valid': False, 'error': str(e)}), 400

    G        = cfg.get('G')
    bodies   = cfg.get('bodies', [])
    soft     = cfg.get('softening', 0.5)

    if G is None or not isinstance(bodies, list) or len(bodies) < 1:
        return jsonify({'valid': False, 'error': 'Missing required fields: G, bodies[]'}), 400

    required = {'name', 'x', 'y', 'vx', 'vy', 'mass'}
    for i, b in enumerate(bodies):
        missing = required - set(b.keys())
        if missing:
            return jsonify({'valid': False,
                            'error': f'Body {i} missing fields: {missing}'}), 400

    # Compute total energy E = KE + PE
    ke = sum(0.5 * b['mass'] * (b['vx']**2 + b['vy']**2) for b in bodies)
    pe = 0.0
    for i in range(len(bodies)):
        for j in range(i + 1, len(bodies)):
            dx  = bodies[j]['x'] - bodies[i]['x']
            dy  = bodies[j]['y'] - bodies[i]['y']
            r   = math.sqrt(dx*dx + dy*dy + soft**2)
            pe -= G * bodies[i]['mass'] * bodies[j]['mass'] / r

    E0    = ke + pe
    bound = E0 < 0
    warning = None
    if abs(E0) < 1e-3 * (abs(ke) + 1):
        warning = 'System is at escape threshold — parabolic orbit.'
    elif E0 > 0:
        warning = ('System is unbound (E > 0) — bodies will escape. '
                   'This is correct for hyperbolic scenarios like slingshots.')

    return jsonify({
        'valid':    True,
        'n_bodies': len(bodies),
        'E0':       round(E0, 2),
        'KE':       round(ke, 2),
        'PE':       round(pe, 2),
        'bound':    bound,
        'warning':  warning,
    })


# ── Concepts ─────────────────────────────────────────────────

@api_bp.route('/concepts/<key>')
def get_concept(key):
    data = fetch_wiki_summary(key)
    if not data:
        return jsonify({'error': 'not found'}), 404
    return jsonify(data)
