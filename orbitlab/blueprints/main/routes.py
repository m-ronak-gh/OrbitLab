from flask import render_template, request, redirect, url_for, abort
from flask_login import login_required, current_user
from ...extensions import db
from ...models.simulation import Simulation
from ...models.demo import Demo
from ...services.wiki import CONCEPT_WIKI_MAP, CONCEPT_LABELS, fetch_wiki_summary
from . import main_bp

PAGE_SIZE = 12


@main_bp.route('/')
def index():
    recent = (Simulation.query
              .filter_by(is_public=True)
              .order_by(Simulation.created_at.desc())
              .limit(3).all())
    demo_count = Demo.query.filter_by(is_published=True).count()
    return render_template('index.html', recent=recent, demo_count=demo_count)


@main_bp.route('/sandbox')
def sandbox():
    sim_id   = request.args.get('id')
    demo_key = request.args.get('demo')
    return render_template('sandbox.html', sim_id=sim_id, demo_key=demo_key)


@main_bp.route('/demos')
def demos():
    all_demos = (Demo.query
                 .filter_by(is_published=True)
                 .order_by(Demo.sort_order)
                 .all())
    return render_template('demos.html', demos=all_demos)


@main_bp.route('/concepts')
def concepts():
    return render_template('concepts.html',
                           concepts=CONCEPT_WIKI_MAP,
                           concept_labels=CONCEPT_LABELS)


@main_bp.route('/concepts/<key>')
def concept_detail(key):
    if key not in CONCEPT_WIKI_MAP:
        abort(404)
    info = fetch_wiki_summary(key)
    related_demos = (Demo.query
                     .filter(Demo.concepts.contains(key))
                     .filter_by(is_published=True)
                     .all())
    return render_template('concept_detail.html',
                           key=key,
                           label=CONCEPT_LABELS.get(key, key),
                           info=info,
                           related_demos=related_demos)


@main_bp.route('/gallery')
def gallery():
    q    = request.args.get('q', '').strip()
    scen = request.args.get('scenario', '')
    page = request.args.get('page', 1, type=int)

    query = Simulation.query.filter_by(is_public=True)
    if q:
        query = query.filter(Simulation.title.ilike(f'%{q}%'))
    if scen:
        query = query.filter_by(scenario=scen)

    pagination = (query
                  .order_by(Simulation.created_at.desc())
                  .paginate(page=page, per_page=PAGE_SIZE, error_out=False))

    return render_template('gallery.html',
                           simulations=pagination.items,
                           pagination=pagination,
                           q=q,
                           scen=scen)


@main_bp.route('/profile')
@login_required
def profile():
    my_sims = (Simulation.query
               .filter_by(user_id=current_user.id)
               .order_by(Simulation.created_at.desc())
               .all())
    return render_template('profile.html', my_sims=my_sims)


# Legacy redirect — keep working links that point to /dashboard
@main_bp.route('/dashboard')
@login_required
def dashboard():
    return redirect(url_for('main.profile'))
