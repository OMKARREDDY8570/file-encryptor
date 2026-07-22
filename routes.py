import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file, current_app
from database import db
from models import FileRecord, AppSetting
from crypto import CryptoEngine
from utils import (
    secure_delete,
    generate_random_password,
    format_file_size,
    sanitize_filename,
    cleanup_stale_files
)

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    recent_encryptions = FileRecord.query.filter_by(action_type='encrypt').order_by(FileRecord.created_at.desc()).limit(5).all()
    recent_decryptions = FileRecord.query.filter_by(action_type='decrypt').order_by(FileRecord.created_at.desc()).limit(5).all()
    total_files = FileRecord.query.count()
    return render_template(
        'index.html',
        recent_encryptions=recent_encryptions,
        recent_decryptions=recent_decryptions,
        total_files=total_files,
        format_file_size=format_file_size
    )

@bp.route('/encrypt', methods=['GET', 'POST'])
def encrypt():
    if request.method == 'GET':
        return render_template('encrypt.html')

    if 'file' not in request.files:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
            return jsonify({'success': False, 'error': 'No file uploaded.'}), 400
        flash('No file selected.', 'error')
        return redirect(request.url)

    file = request.files['file']
    password = request.form.get('password', '')

    if not file or file.filename == '':
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': 'Empty file submitted.'}), 400
        flash('Please select a valid file to encrypt.', 'error')
        return redirect(request.url)

    if not password:
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': 'Password is required.'}), 400
        flash('Encryption password is required.', 'error')
        return redirect(request.url)

    original_filename = sanitize_filename(file.filename)
    file_ext = os.path.splitext(original_filename)[1]
    unique_id = str(uuid.uuid4())
    
    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    
    temp_input_path = os.path.join(upload_dir, f"temp_in_{unique_id}")
    encrypted_filename = f"{original_filename}.enc"
    temp_output_path = os.path.join(upload_dir, f"temp_out_{unique_id}.enc")

    try:
        file.save(temp_input_path)
        
        meta = CryptoEngine.encrypt_file(temp_input_path, temp_output_path, password)
        
        record = FileRecord(
            file_id=unique_id,
            filename=original_filename,
            file_extension=file_ext,
            original_size=meta['original_size'],
            processed_size=meta['encrypted_size'],
            file_hash=meta['original_hash'],
            action_type='encrypt',
            status='success',
            download_filename=encrypted_filename,
            stored_path=temp_output_path
        )
        db.session.add(record)
        db.session.commit()

        # Secure delete temporary unencrypted input file immediately
        secure_delete(temp_input_path)

        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': True,
                'file_id': unique_id,
                'filename': original_filename,
                'encrypted_filename': encrypted_filename,
                'original_size': format_file_size(meta['original_size']),
                'encrypted_size': format_file_size(meta['encrypted_size']),
                'hash': meta['original_hash'],
                'download_url': url_for('main.download_file', file_id=unique_id)
            })

        flash('File encrypted successfully!', 'success')
        return redirect(url_for('main.download_file', file_id=unique_id))

    except Exception as e:
        secure_delete(temp_input_path)
        secure_delete(temp_output_path)
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': f"Encryption failed: {str(e)}"}), 500
        flash(f"Encryption error: {str(e)}", 'error')
        return redirect(request.url)

@bp.route('/decrypt', methods=['GET', 'POST'])
def decrypt():
    if request.method == 'GET':
        return render_template('decrypt.html')

    if 'file' not in request.files:
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': 'No file provided.'}), 400
        flash('No encrypted file selected.', 'error')
        return redirect(request.url)

    file = request.files['file']
    password = request.form.get('password', '')

    if not file or file.filename == '':
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': 'Empty file submitted.'}), 400
        flash('Please select an encrypted file.', 'error')
        return redirect(request.url)

    if not password:
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': 'Password is required.'}), 400
        flash('Decryption password is required.', 'error')
        return redirect(request.url)

    encrypted_filename = sanitize_filename(file.filename)
    # Strip .enc extension if present for restored filename
    if encrypted_filename.endswith('.enc'):
        restored_filename = encrypted_filename[:-4]
    else:
        restored_filename = f"decrypted_{encrypted_filename}"

    file_ext = os.path.splitext(restored_filename)[1]
    unique_id = str(uuid.uuid4())
    
    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    
    temp_input_path = os.path.join(upload_dir, f"temp_enc_{unique_id}")
    temp_output_path = os.path.join(upload_dir, f"temp_dec_{unique_id}")

    try:
        file.save(temp_input_path)
        enc_size = os.path.getsize(temp_input_path)
        
        meta = CryptoEngine.decrypt_file(temp_input_path, temp_output_path, password)
        
        record = FileRecord(
            file_id=unique_id,
            filename=restored_filename,
            file_extension=file_ext,
            original_size=enc_size,
            processed_size=meta['decrypted_size'],
            file_hash=meta['decrypted_hash'],
            action_type='decrypt',
            status='success',
            download_filename=restored_filename,
            stored_path=temp_output_path
        )
        db.session.add(record)
        db.session.commit()

        # Securely erase the temporary encrypted input file
        secure_delete(temp_input_path)

        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': True,
                'file_id': unique_id,
                'filename': restored_filename,
                'decrypted_size': format_file_size(meta['decrypted_size']),
                'hash': meta['decrypted_hash'],
                'download_url': url_for('main.download_file', file_id=unique_id)
            })

        flash('File decrypted successfully!', 'success')
        return redirect(url_for('main.download_file', file_id=unique_id))

    except ValueError as ve:
        secure_delete(temp_input_path)
        secure_delete(temp_output_path)
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': str(ve)}), 400
        flash(str(ve), 'error')
        return redirect(request.url)
    except Exception as e:
        secure_delete(temp_input_path)
        secure_delete(temp_output_path)
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': f"Decryption failure: {str(e)}"}), 500
        flash(f"Decryption error: {str(e)}", 'error')
        return redirect(request.url)

@bp.route('/upload', methods=['POST'])
def upload():
    """Preliminary AJAX upload endpoint to calculate SHA-256 and inspect file before processing."""
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file uploaded.'}), 400

    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'success': False, 'error': 'Empty file.'}), 400

    original_filename = sanitize_filename(file.filename)
    unique_id = str(uuid.uuid4())
    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    temp_path = os.path.join(upload_dir, f"inspect_{unique_id}")

    try:
        file.save(temp_path)
        file_size = os.path.getsize(temp_path)
        sha256 = CryptoEngine.calculate_sha256(temp_path)
        secure_delete(temp_path)

        return jsonify({
            'success': True,
            'filename': original_filename,
            'size_bytes': file_size,
            'formatted_size': format_file_size(file_size),
            'extension': os.path.splitext(original_filename)[1] or '.bin',
            'sha256': sha256
        })
    except Exception as e:
        secure_delete(temp_path)
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/download/<file_id>', methods=['GET'])
def download_file(file_id):
    record = FileRecord.query.filter_by(file_id=file_id).first_or_404()

    if not record.stored_path or not os.path.exists(record.stored_path):
        flash('File is no longer available for download or has expired.', 'error')
        return redirect(url_for('main.history'))

    return send_file(
        record.stored_path,
        as_attachment=True,
        download_name=record.download_filename or record.filename
    )

@bp.route('/history')
def history():
    records = FileRecord.query.order_by(FileRecord.created_at.desc()).all()
    return render_template('history.html', records=records, format_file_size=format_file_size)

@bp.route('/history/delete/<file_id>', methods=['POST'])
def delete_history_item(file_id):
    record = FileRecord.query.filter_by(file_id=file_id).first_or_404()
    if record.stored_path and os.path.exists(record.stored_path):
        secure_delete(record.stored_path)
    
    db.session.delete(record)
    db.session.commit()

    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'message': 'Record deleted successfully.'})
    
    flash('History item deleted.', 'success')
    return redirect(url_for('main.history'))

@bp.route('/history/clear', methods=['POST'])
def clear_history():
    records = FileRecord.query.all()
    for rec in records:
        if rec.stored_path and os.path.exists(rec.stored_path):
            secure_delete(rec.stored_path)
        db.session.delete(rec)
    db.session.commit()

    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'message': 'All history cleared.'})

    flash('History wiped cleanly.', 'success')
    return redirect(url_for('main.history'))

@bp.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        theme = request.form.get('default_theme', 'dark')
        auto_cleanup = request.form.get('auto_cleanup', '60')
        max_size = request.form.get('max_upload_size', '100')

        AppSetting.set_val('default_theme', theme)
        AppSetting.set_val('auto_cleanup_minutes', auto_cleanup)
        AppSetting.set_val('max_upload_size_mb', max_size)

        flash('Settings updated successfully.', 'success')
        return redirect(url_for('main.settings'))

    current_settings = {
        'default_theme': AppSetting.get_val('default_theme', 'dark'),
        'auto_cleanup_minutes': AppSetting.get_val('auto_cleanup_minutes', '60'),
        'max_upload_size_mb': AppSetting.get_val('max_upload_size_mb', '100')
    }
    return render_template('settings.html', settings=current_settings)

@bp.route('/api/password', methods=['GET'])
def api_password():
    length = int(request.args.get('length', 16))
    symbols = request.args.get('symbols', 'true').lower() == 'true'
    digits = request.args.get('digits', 'true').lower() == 'true'
    uppercase = request.args.get('uppercase', 'true').lower() == 'true'

    pwd = generate_random_password(
        length=length,
        include_uppercase=uppercase,
        include_digits=digits,
        include_symbols=symbols
    )
    return jsonify({'success': True, 'password': pwd})

@bp.route('/api/hash', methods=['POST'])
def api_hash():
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file provided.'}), 400
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'success': False, 'error': 'Empty file.'}), 400

    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    temp_path = os.path.join(upload_dir, f"hash_check_{uuid.uuid4()}")
    
    try:
        file.save(temp_path)
        sha256 = CryptoEngine.calculate_sha256(temp_path)
        secure_delete(temp_path)
        return jsonify({'success': True, 'sha256': sha256})
    except Exception as e:
        secure_delete(temp_path)
        return jsonify({'success': False, 'error': str(e)}), 500
