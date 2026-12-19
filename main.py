from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db, Thread, Comment, Screenshot, Guide, Report
from forms import ThreadForm, CommentForm

main_bp = Blueprint('main', __name__)


@main_bp.route('/forum')
def forum_list():
    tag = request.args.get('tag', '').strip()
    q = request.args.get('q', '').strip()

    query = Thread.query
    if tag:
        query = query.filter(Thread.game_tag == tag)
    if q:
        like = f'%{q}%'
        query = query.filter(db.or_(Thread.title.ilike(like), Thread.body.ilike(like)))

    threads = query.order_by(Thread.created_at.desc()).all()
    tags = [row[0] for row in db.session.query(Thread.game_tag).distinct().all()]

    return render_template('forum/list.html', threads=threads, tags=tags,
                           selected_tag=tag, q=q)


@main_bp.route('/forum/new', methods=['GET', 'POST'])
@login_required
def forum_new():
    form = ThreadForm()
    if form.validate_on_submit():
        thread = Thread(
            title=form.title.data.strip(),
            body=form.body.data.strip(),
            game_tag=form.game_tag.data,
            author_id=current_user.id,
        )
        db.session.add(thread)
        db.session.commit()
        flash('Тема создана!', 'success')
        return redirect(url_for('main.forum_thread', thread_id=thread.id))

    return render_template('forum/new.html', form=form)


@main_bp.route('/forum/<int:thread_id>', methods=['GET', 'POST'])
def forum_thread(thread_id):
    thread = Thread.query.get_or_404(thread_id)
    form = CommentForm()

    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash('Войдите, чтобы комментировать', 'error')
            return redirect(url_for('auth.login', next=request.path))

        comment = Comment(
            body=form.body.data.strip(),
            author_id=current_user.id,
            thread_id=thread.id,
        )
        db.session.add(comment)
        db.session.commit()
        flash('Комментарий добавлен', 'success')
        return redirect(url_for('main.forum_thread', thread_id=thread.id))

    comments = thread.comments.order_by(Comment.created_at.asc()).all()
    return render_template('forum/thread.html', thread=thread,
                           comments=comments, form=form)


@main_bp.route('/thread/<int:thread_id>/delete', methods=['POST'])
@login_required
def thread_delete(thread_id):
    thread = Thread.query.get_or_404(thread_id)
    if thread.author_id != current_user.id and not current_user.is_admin:
        abort(403)
    db.session.delete(thread)
    db.session.commit()
    flash('Тема удалена', 'success')
    return redirect(url_for('main.forum_list'))


@main_bp.route('/profile')
@login_required
def profile():
    threads = Thread.query.filter_by(author_id=current_user.id).order_by(Thread.created_at.desc()).all()
    screenshots = Screenshot.query.filter_by(author_id=current_user.id).order_by(Screenshot.created_at.desc()).all()
    guides = Guide.query.filter_by(author_id=current_user.id).order_by(Guide.created_at.desc()).all()
    return render_template('profile.html', threads=threads, screenshots=screenshots, guides=guides)


@main_bp.route('/report', methods=['POST'])
@login_required
def report_create():
    target_type = request.form.get('target_type')
    target_id = request.form.get('target_id', type=int)
    reason = request.form.get('reason', '').strip()

    if target_type not in ('thread', 'comment', 'screenshot', 'guide') or not target_id or len(reason) < 5:
        flash('Некорректная жалоба', 'error')
        return redirect(request.referrer or url_for('index'))

    report = Report(target_type=target_type, target_id=target_id,
                    reporter_id=current_user.id, reason=reason)
    db.session.add(report)
    db.session.commit()
    flash('Жалоба отправлена администратору', 'success')
    return redirect(request.referrer or url_for('index'))