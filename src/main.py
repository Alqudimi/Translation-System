import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from src.models.user import db
from src.models.dictionary import DictionaryEntry, SearchLog
from src.routes.user import user_bp
from src.routes.translation import translation_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
# Load the secret key from the environment so it is not committed to the repository.
# Generate one with: python3 -c 'import secrets; print(secrets.token_hex(32))'
app.config['SECRET_KEY'] = os.environ.get(
    'FLASK_SECRET_KEY',
    os.environ.get('SECRET_KEY'),
)
if not app.config['SECRET_KEY']:
    raise RuntimeError(
        "FLASK_SECRET_KEY environment variable is not set. "
        "Generate a secure key with: python3 -c 'import secrets; print(secrets.token_hex(32))' "
        "and export it as FLASK_SECRET_KEY before starting the app."
    )

app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(translation_bp, url_prefix='/api')

# uncomment if you need to use database
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
with app.app_context():
    db.create_all()

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    # Enable the interactive debugger only in development.
    # Production deployments must keep debug mode off (debug=True exposes the
    # Werkzeug debugger and source code to any attacker).
    debug = os.environ.get('FLASK_DEBUG', '').lower() in ('1', 'true', 'yes')
    app.run(host='0.0.0.0', port=5000, debug=debug)
