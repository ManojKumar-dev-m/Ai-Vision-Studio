from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import login_required, current_user
from app import db
from models.user_model import User
from models.image_model import Image
from models.credit_model import UsageLog
from sqlalchemy import func
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.before_request
@login_required
def require_admin():
    if current_user.role != 'admin':
        abort(403)

@admin_bp.route('/dashboard')
def dashboard():
    # Overall statistics
    total_users = User.query.count()
    total_images = Image.query.count()
    total_credits_used = UsageLog.query.filter_by(action='Image Generation').count()
    
    # Get user list for moderation table
    users = User.query.order_by(User.created_at.desc()).limit(10).all()

    # Data for Chart.js (Images generated per day for the last 7 days)
    today = datetime.utcnow().date()
    dates = [(today - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(6, -1, -1)]
    
    # Fetch image counts group by date
    # SQLite specific way:
    results = db.session.query(
        func.date(Image.created_at).label('date'), 
        func.count(Image.id).label('count')
    ).group_by('date').all()
    
    counts_dict = {result.date: result.count for result in results}
    chart_data = [counts_dict.get(date, 0) for date in dates]

    return render_template('admin_dashboard.html', 
                           total_users=total_users, 
                           total_images=total_images, 
                           total_credits_used=total_credits_used,
                           users=users,
                           chart_labels=dates,
                           chart_data=chart_data)

@admin_bp.route('/users')
def users_list():
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(page=page, per_page=15)
    return render_template('admin_users.html', users=users)

@admin_bp.route('/user/<int:user_id>/delete', methods=['POST'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete an admin user.', 'danger')
        return redirect(url_for('admin.users_list'))
        
    db.session.delete(user)
    db.session.commit()
    flash(f"User {user.username} deleted.", 'success')
    return redirect(url_for('admin.users_list'))
    
@admin_bp.route('/user/<int:user_id>/add_credits', methods=['POST'])
def add_credits(user_id):
    user = User.query.get_or_404(user_id)
    amount = request.form.get('amount', type=int)
    
    if amount and amount > 0:
        user.credits += amount
        log = UsageLog(user_id=user.id, action="Admin Top-up", details=f"Added {amount} credits")
        db.session.add(log)
        db.session.commit()
        flash(f"Added {amount} credits to {user.username}.", 'success')
    else:
        flash("Invalid credit amount.", 'danger')
        
    return redirect(url_for('admin.users_list'))
