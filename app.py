import os
import threading
import time
from flask import Flask, render_template
from config import Config
from database import db
from utils import cleanup_stale_files

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    from routes import bp as main_bp
    app.register_blueprint(main_bp)

    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['BASE_DIR'], 'instance'), exist_ok=True)

    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(413)
    def request_entity_too_large(e):
        return render_template('404.html', error_title="File Too Large", error_message="Uploaded file exceeds the maximum allowed limit."), 413

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('404.html', error_title="500 Internal Error", error_message="An unexpected server error occurred. Please try again."), 500

    # Initialize Database Tables
    with app.app_context():
        db.create_all()

    # Background file cleanup thread
    def start_background_cleanup():
        def run_cleanup():
            while True:
                try:
                    time.sleep(1800) # Run every 30 minutes
                    cleanup_stale_files(app.config['UPLOAD_FOLDER'], max_age_seconds=app.config['FILE_EXPIRY_MINUTES'] * 60)
                except Exception as err:
                    print(f"Background cleanup error: {err}")

        thread = threading.Thread(target=run_cleanup, daemon=True)
        thread.start()

    start_background_cleanup()

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
