import os
import uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify, abort
from flask_login import login_required, current_user
from PIL import Image
from models import db, Screenshot, Like
from forms import ScreenshotForm

screenshots_bp = Blueprint('screenshots', __name__, url_prefix='/screenshots')


def save_optimized_image(file_storage):
    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)

    ext = os.path.splitext(file_storage.filename)[1].lower()
    if ext not in ('.jpg', '.jpeg', '.png', '.gif', '.webp'):
        ext = '.jpg'

    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(upload_dir, filename)

    img = Image.open(file_storage.stream)
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')

    max_width = 1200
    if img.width > max_width:
        ratio = max_width / img.width
        new_size = (max_width, int(img.height * ratio))
        img = img.resize(new_size, Image.LANCZOS)

    if ext in ('.jpg', '.jpeg'):
        img.save(filepath, 'JPEG', quality=80, optimize=True)
    else:
        img.save(filepath)

    return filename


@screenshots_bp.route('/')
def gallery():
    tag = request.args.get('tag', '').strip()
    query = Screenshot.query
    if tag:
        query = query.filter(Screenshot.game_tag == tag)
    screenshots = query.order_by(Screenshot.created_at.desc()).all()
    tags = [row[0] for row in db.session.query(Screenshot.game_tag).distinct().all()]

    liked_ids = set()
    if current_user.is_authenticated:
        likes = Like.query.filter_by(user_id=current_user.id, target_type='screenshot').all()
        liked_ids = {l.target_id for l in likes}

    return render_template('screenshots/gallery.html', screenshots=screenshots,
                           tags=tags, selected_tag=tag, liked_ids=liked_ids)


@screenshots_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    form = ScreenshotForm()
    if form.validate_on_submit():
        filename = save_optimized_image(form.image.data)
        shot = Screenshot(
            filename=filename,
            description=form.description.data.strip(),
            game_tag=form.game_tag.data,
            author_id=current_user.id,
        )
        db.session.add(shot)
        db.session.commit()
        flash('Скриншот загружен!', 'success')
        return redirect(url_for('screenshots.gallery'))

    return render_template('screenshots/upload.html', form=form)


@screenshots_bp.route('/<int:shot_id>/like', methods=['POST'])
@login_required
def like(shot_id):
    shot = Screenshot.query.get_or_404(shot_id)
    existing = Like.query.filter_by(
        user_id=current_user.id,
        target_type='screenshot',
        target_id=shot.id
    ).first()

    if existing:
        db.session.delete(existing)
        shot.likes_count = max(0, shot.likes_count - 1)
        liked = False
    else:
        db.session.add(Like(user_id=current_user.id, target_type='screenshot', target_id=shot.id))
        shot.likes_count += 1
        liked = True

    db.session.commit()
    return jsonify({'likes': shot.likes_count, 'liked': liked})


@screenshots_bp.route('/<int:shot_id>/delete', methods=['POST'])
@login_required
def delete(shot_id):
    shot = Screenshot.query.get_or_404(shot_id)
    if shot.author_id != current_user.id and not current_user.is_admin:
        abort(403)

    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], shot.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    db.session.delete(shot)
    db.session.commit()
    flash('Скриншот удалён', 'success')
    return redirect(url_for('screenshots.gallery'))