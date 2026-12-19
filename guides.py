from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, jsonify
from flask_login import login_required, current_user
from models import db, Guide, Like
from forms import GuideForm

guides_bp = Blueprint('guides', __name__, url_prefix='/guides')


@guides_bp.route('/')
def guide_list():
    category = request.args.get('category', '').strip()
    q = request.args.get('q', '').strip()

    query = Guide.query
    if category:
        query = query.filter(Guide.category == category)
    if q:
        like = f'%{q}%'
        query = query.filter(db.or_(Guide.title.ilike(like), Guide.body.ilike(like)))

    guides = query.order_by(Guide.is_pinned.desc(), Guide.created_at.desc()).all()
    categories = [row[0] for row in db.session.query(Guide.category).distinct().all()]

    return render_template('guides/list.html', guides=guides, categories=categories,
                           selected_category=category, q=q)


@guides_bp.route('/new', methods=['GET', 'POST'])
@login_required
def guide_new():
    form = GuideForm()
    if form.validate_on_submit():
        guide = Guide(
            title=form.title.data.strip(),
            body=form.body.data.strip(),
            category=form.category.data,
            author_id=current_user.id,
        )
        db.session.add(guide)
        db.session.commit()
        flash('Гайд создан!', 'success')
        return redirect(url_for('guides.guide_view', guide_id=guide.id))

    return render_template('guides/edit.html', form=form, is_new=True)


@guides_bp.route('/<int:guide_id>')
def guide_view(guide_id):
    guide = Guide.query.get_or_404(guide_id)
    return render_template('guides/view.html', guide=guide)


@guides_bp.route('/<int:guide_id>/edit', methods=['GET', 'POST'])
@login_required
def guide_edit(guide_id):
    guide = Guide.query.get_or_404(guide_id)
    if guide.author_id != current_user.id and not current_user.is_admin:
        abort(403)

    form = GuideForm(obj=guide)
    if form.validate_on_submit():
        guide.title = form.title.data.strip()
        guide.category = form.category.data
        guide.body = form.body.data.strip()
        db.session.commit()
        flash('Гайд обновлён!', 'success')
        return redirect(url_for('guides.guide_view', guide_id=guide.id))

    return render_template('guides/edit.html', form=form, is_new=False, guide=guide)


@guides_bp.route('/<int:guide_id>/vote', methods=['POST'])
@login_required
def guide_vote(guide_id):
    guide = Guide.query.get_or_404(guide_id)
    data = request.get_json(silent=True) or {}
    value = int(data.get('value', 0))
    if value not in (1, -1):
        return jsonify({'error': 'invalid value'}), 400

    existing = Like.query.filter_by(
        user_id=current_user.id,
        target_type='guide',
        target_id=guide.id
    ).first()

    if existing:
        db.session.delete(existing)
        guide.rating_sum = max(0, guide.rating_sum - 5)
        guide.rating_count = max(0, guide.rating_count - 1)
        voted = False
    else:
        db.session.add(Like(user_id=current_user.id, target_type='guide', target_id=guide.id))
        guide.rating_sum += 5
        guide.rating_count += 1
        voted = True

    db.session.commit()
    return jsonify({
        'rating': guide.rating,
        'rating_count': guide.rating_count,
        'voted': voted
    })


@guides_bp.route('/<int:guide_id>/pin', methods=['POST'])
@login_required
def guide_pin(guide_id):
    if not current_user.is_admin:
        abort(403)
    guide = Guide.query.get_or_404(guide_id)
    guide.is_pinned = not guide.is_pinned
    db.session.commit()
    flash('Гайд ' + ('закреплён' if guide.is_pinned else 'откреплён'), 'success')
    return redirect(url_for('guides.guide_view', guide_id=guide.id))


@guides_bp.route('/<int:guide_id>/delete', methods=['POST'])
@login_required
def guide_delete(guide_id):
    guide = Guide.query.get_or_404(guide_id)
    if guide.author_id != current_user.id and not current_user.is_admin:
        abort(403)
    db.session.delete(guide)
    db.session.commit()
    flash('Гайд удалён', 'success')
    return redirect(url_for('guides.guide_list'))