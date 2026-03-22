import os
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app, send_file, jsonify
from flask_login import login_required, current_user
from app import db
from models.image_model import Image
from models.credit_model import UsageLog
from services.ai_service import generate_and_save_image, enhance_prompt, describe_image
from services.credit_service import deduct_credit
import logging

logger = logging.getLogger(__name__)

image_bp = Blueprint('image', __name__)

@image_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('image.dashboard'))
    return redirect(url_for('auth.login'))

@image_bp.route('/dashboard')
@login_required
def dashboard():
    total_generated = Image.query.filter_by(user_id=current_user.id).count()
    recent_images = Image.query.filter_by(user_id=current_user.id).order_by(Image.created_at.desc()).limit(4).all()
    return render_template('dashboard.html', total_generated=total_generated, recent_images=recent_images)

@image_bp.route('/generator', methods=['GET', 'POST'])
@login_required
def generator():
    if request.method == 'POST':
        prompt = request.form.get('prompt')
        negative_prompt = request.form.get('negative_prompt')
        style = request.form.get('style')
        size = request.form.get('size')
        
        # Validation checks
        if not prompt:
            flash('Please enter a prompt.', 'warning')
            return redirect(url_for('image.generator'))
            
        if current_user.credits <= 0:
            flash('Insufficient credits. Please top up your account.', 'danger')
            return redirect(url_for('image.generator'))
            
        # Combine prompt with style elements
        full_prompt = prompt
        if style and style != "None":
            full_prompt += f", in {style} style"
        if negative_prompt:
            full_prompt += f", negative prompt: {negative_prompt}"
            
        # Call Hugging Face API
        filename, error = generate_and_save_image(full_prompt, size=size)
        
        if error:
            flash(f"Error generating image: {error}", 'danger')
        elif filename:
            # Deduct credit
            if deduct_credit(current_user, action="Image Generation", details=prompt[:50]):
                # Save into database
                new_image = Image(user_id=current_user.id, prompt=prompt, negative_prompt=negative_prompt, 
                                  image_path=filename, style=style, size=size)
                db.session.add(new_image)
                db.session.commit()
                flash('Image generated successfully!', 'success')
                return redirect(url_for('image.gallery'))
            else:
                flash('Error deducting credits.', 'danger')
                
    return render_template('generator.html')

@image_bp.route('/enhance-prompt', methods=['POST'])
@login_required
def api_enhance_prompt():
    data = request.get_json()
    prompt = data.get('prompt')
    
    if not prompt:
        return jsonify({'error': 'No prompt provided.'}), 400
        
    enhanced_prompt, error = enhance_prompt(prompt)
    
    if error:
        return jsonify({'error': error}), 500
        
    return jsonify({'enhanced_prompt': enhanced_prompt})

@image_bp.route('/describe-image', methods=['POST'])
@login_required
def api_describe_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image part in the request.'}), 400
        
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected.'}), 400
        
    if file:
        # Check size limit (5MB)
        file.seek(0, os.SEEK_END)
        file_length = file.tell()
        file.seek(0)
        
        if file_length > 5 * 1024 * 1024:
            return jsonify({'error': 'Image file size exceeds the 5MB limit.'}), 400
            
        filename = file.filename.lower()
        if not (filename.endswith('.jpg') or filename.endswith('.jpeg') or filename.endswith('.png')):
            return jsonify({'error': 'Only JPG and PNG images are supported.'}), 400
            
        image_bytes = file.read()
        logger.info(f"Processing image {filename} ({file_length} bytes) for description.")
        
        description, error = describe_image(image_bytes)
        
        if error:
            logger.error(f"Describe image route error: {error}")
            # If the model is loading, it's typically a 503 Service Unavailable or 429 Too Many Requests equivalent, keeping 500 as fallback but passing the message
            status_code = 503 if "loading" in error.lower() else 500
            return jsonify({'error': error}), status_code
            
        logger.info("Successfully generated image description.")
        return jsonify({'description': description})

@image_bp.route('/gallery')
@login_required
def gallery():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('search', '')
    
    if search_query:
        images = Image.query.filter(Image.user_id == current_user.id, Image.prompt.contains(search_query))\
            .order_by(Image.created_at.desc()).paginate(page=page, per_page=12)
    else:
        images = Image.query.filter_by(user_id=current_user.id).order_by(Image.created_at.desc()).paginate(page=page, per_page=12)
        
    return render_template('gallery.html', images=images, search_query=search_query)

@image_bp.route('/image/<int:image_id>/delete', methods=['POST'])
@login_required
def delete_image(image_id):
    img = Image.query.get_or_404(image_id)
    if img.user_id != current_user.id:
        flash('You do not have permission to delete this image.', 'danger')
        return redirect(url_for('image.gallery'))
        
    # Delete from filesystem
    try:
        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], img.image_path))
    except FileNotFoundError:
        pass # Image already deleted from FS
        
    # Delete from DB
    db.session.delete(img)
    db.session.commit()
    flash('Image deleted successfully.', 'info')
    return redirect(url_for('image.gallery'))

@image_bp.route('/image/<int:image_id>/download')
@login_required
def download_image(image_id):
    img = Image.query.get_or_404(image_id)
    if img.user_id != current_user.id:
        flash('You do not have permission to download this image.', 'danger')
        return redirect(url_for('image.gallery'))
        
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], img.image_path)
    return send_file(filepath, as_attachment=True, download_name=f"ai_vision_{img.id}.png")
