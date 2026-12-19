from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from models import db, User, Thread, Screenshot, Guide, Report

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    stats = {
        'users': User.query.count(),
        'threads': Thread.query.count(),
        'screenshots': Screenshot.query.count(),
        'guides': Guide.query.count(),
        'reports_open': Report.query.filter_by(status='open').count(),
        'banned': User.query.filter_by(is_banned=True).count(),
    }
    reports = Report.query.filter_by(status='open').order_by(Report.created_at.desc()).all()
    return render_template('admin/dashboard.html', stats=stats, reports=reports)


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)


@admin_bp.route('/users/<int:user_id>/ban', methods=['POST'])
@login_required
@admin_required
def user_ban(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Нельзя забанить себя', 'error')
        return redirect(url_for('admin.users'))
    user.is_banned = not user.is_banned
    db.session.commit()
    flash(f"Пользователь {user.username} {'заблокирован' if user.is_banned else 'разблокирован'}", 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/reports')
@login_required
@admin_required
def reports():
    all_reports = Report.query.order_by(Report.created_at.desc()).all()
    return render_template('admin/reports.html', reports=all_reports)


@admin_bp.route('/reports/<int:report_id>/<action>', methods=['POST'])
@login_required
@admin_required
def report_action(report_id, action):
    report = Report.query.get_or_404(report_id)
    if action == 'resolve':
        report.status = 'resolved'
    elif action == 'dismiss':
        report.status = 'dismissed'
    else:
        abort(404)
    db.session.commit()
    flash('Статус жалобы обновлён', 'success')
    return redirect(url_for('admin.reports'))