import json
from flask import render_template, request, redirect, url_for, flash, abort, jsonify
from flask_login import login_required, current_user
from ...extensions import db
from ...models.user import User
from ...models.simulation import Simulation
from ...models.demo import Demo
from . import admin_bp

PAGE_SIZE = 20


def require_admin():
    if not current_user.is_authenticated or not current_user.is_admin:
        abort(403)


# ── Overview ──────────────────────────────────────────────────

@admin_bp.route('/')
@login_required
def overview():
    require_admin()
    return render_template('admin/index.html',
                           user_count   = User.query.count(),
                           sim_count    = Simulation.query.count(),
                           demo_count   = Demo.query.count(),
                           pub_demos    = Demo.query.filter_by(is_published=True).count())


# ── Users ─────────────────────────────────────────────────────

@admin_bp.route('/users')
@login_required
def users():
    require_admin()
    page  = request.args.get('page', 1, type=int)
    paged = (User.query
             .order_by(User.created_at.desc())
             .paginate(page=page, per_page=PAGE_SIZE, error_out=False))
    return render_template('admin/users.html', pagination=paged)


@admin_bp.route('/users/<int:uid>/role', methods=['POST'])
@login_required
def set_role(uid):
    require_admin()
    user = User.query.get_or_404(uid)
    new_role = request.form.get('role', 'user')
    if new_role not in ('user', 'admin'):
        flash('Invalid role.')
        return redirect(url_for('admin.users'))
    user.role = new_role
    db.session.commit()
    flash(f'{user.username} is now {new_role}.')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:uid>/delete', methods=['POST'])
@login_required
def delete_user(uid):
    require_admin()
    if uid == current_user.id:
        flash("You can't delete your own account.")
        return redirect(url_for('admin.users'))
    user = User.query.get_or_404(uid)
    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.username} deleted.')
    return redirect(url_for('admin.users'))


# ── Simulations ───────────────────────────────────────────────

@admin_bp.route('/simulations')
@login_required
def simulations():
    require_admin()
    page  = request.args.get('page', 1, type=int)
    paged = (Simulation.query
             .order_by(Simulation.created_at.desc())
             .paginate(page=page, per_page=PAGE_SIZE, error_out=False))
    return render_template('admin/simulations.html', pagination=paged)


@admin_bp.route('/simulations/<int:sid>/delete', methods=['POST'])
@login_required
def delete_sim(sid):
    require_admin()
    sim = Simulation.query.get_or_404(sid)
    db.session.delete(sim)
    db.session.commit()
    flash('Simulation deleted.')
    return redirect(url_for('admin.simulations'))


# ── Demos ─────────────────────────────────────────────────────

@admin_bp.route('/demos')
@login_required
def demos_list():
    require_admin()
    demos = Demo.query.order_by(Demo.sort_order).all()
    return render_template('admin/demos.html', demos=demos)


@admin_bp.route('/demos/<int:did>/toggle', methods=['POST'])
@login_required
def toggle_demo(did):
    require_admin()
    demo = Demo.query.get_or_404(did)
    demo.is_published = not demo.is_published
    db.session.commit()
    state = 'published' if demo.is_published else 'unpublished'
    flash(f'"{demo.title}" {state}.')
    return redirect(url_for('admin.demos_list'))


@admin_bp.route('/demos/reorder', methods=['POST'])
@login_required
def reorder_demos():
    require_admin()
    items = request.get_json(force=True)  # [{id, sort_order}, ...]
    for item in items:
        demo = Demo.query.get(item['id'])
        if demo:
            demo.sort_order = item['sort_order']
    db.session.commit()
    return jsonify({'status': 'ok'})


@admin_bp.route('/demos/new', methods=['GET', 'POST'])
@login_required
def new_demo():
    require_admin()
    if request.method == 'POST':
        return _save_demo(None)
    return render_template('admin/demo_form.html', demo=None)


@admin_bp.route('/demos/<int:did>/edit', methods=['GET', 'POST'])
@login_required
def edit_demo(did):
    require_admin()
    demo = Demo.query.get_or_404(did)
    if request.method == 'POST':
        return _save_demo(demo)
    return render_template('admin/demo_form.html', demo=demo)


@admin_bp.route('/demos/<int:did>/delete', methods=['POST'])
@login_required
def delete_demo(did):
    require_admin()
    demo = Demo.query.get_or_404(did)
    db.session.delete(demo)
    db.session.commit()
    flash(f'Demo "{demo.title}" deleted.')
    return redirect(url_for('admin.demos_list'))


def _save_demo(demo):
    """Shared create/update logic for demo form POST."""
    key         = request.form.get('key', '').strip().lower().replace(' ', '_')
    title       = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    scenario    = request.form.get('scenario', 'custom')
    difficulty  = request.form.get('difficulty', 'beginner')
    concepts_raw = request.form.get('concepts', '')
    lp_raw      = request.form.get('learning_points', '')
    config_raw  = request.form.get('config_json', '').strip()
    sort_order  = request.form.get('sort_order', 0, type=int)
    is_published = 'is_published' in request.form

    # Validate config JSON
    try:
        cfg = json.loads(config_raw)
        if 'G' not in cfg or 'bodies' not in cfg:
            raise ValueError('config_json must have G and bodies fields.')
    except (json.JSONDecodeError, ValueError) as e:
        flash(f'Config JSON error: {e}')
        return render_template('admin/demo_form.html', demo=demo)

    concepts = json.dumps([c.strip() for c in concepts_raw.split(',') if c.strip()])
    lp       = json.dumps([l.strip() for l in lp_raw.splitlines() if l.strip()])

    if demo is None:
        # Create
        if not key:
            flash('Key is required.')
            return render_template('admin/demo_form.html', demo=None)
        if Demo.query.filter_by(key=key).first():
            flash(f'Key "{key}" already exists.')
            return render_template('admin/demo_form.html', demo=None)
        demo = Demo(
            key             = key,
            title           = title,
            description     = description,
            scenario        = scenario,
            difficulty      = difficulty,
            concepts        = concepts,
            learning_points = lp,
            config_json     = config_raw,
            is_published    = is_published,
            sort_order      = sort_order,
        )
        db.session.add(demo)
        db.session.commit()
        flash(f'Demo "{title}" created.')
    else:
        # Update (key is readonly)
        demo.title           = title
        demo.description     = description
        demo.scenario        = scenario
        demo.difficulty      = difficulty
        demo.concepts        = concepts
        demo.learning_points = lp
        demo.config_json     = config_raw
        demo.is_published    = is_published
        demo.sort_order      = sort_order
        db.session.commit()
        flash(f'Demo "{title}" updated.')

    return redirect(url_for('admin.demos_list'))
