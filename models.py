from datetime import datetime, timezone
import uuid
from database import db

class FileRecord(db.Model):
    __tablename__ = 'file_records'

    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    filename = db.Column(db.String(255), nullable=False)
    file_extension = db.Column(db.String(32), nullable=False)
    original_size = db.Column(db.BigInteger, nullable=False, default=0)
    processed_size = db.Column(db.BigInteger, nullable=False, default=0)
    file_hash = db.Column(db.String(64), nullable=False)
    action_type = db.Column(db.String(16), nullable=False)  # 'encrypt' or 'decrypt'
    status = db.Column(db.String(16), nullable=False, default='success') # 'success' or 'failed'
    download_filename = db.Column(db.String(255), nullable=True)
    stored_path = db.Column(db.String(512), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'file_id': self.file_id,
            'filename': self.filename,
            'file_extension': self.file_extension,
            'original_size': self.original_size,
            'processed_size': self.processed_size,
            'file_hash': self.file_hash,
            'action_type': self.action_type,
            'status': self.status,
            'download_filename': self.download_filename,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }

class AppSetting(db.Model):
    __tablename__ = 'app_settings'

    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(64), unique=True, nullable=False)
    setting_value = db.Column(db.String(255), nullable=False)

    @classmethod
    def get_val(cls, key, default=None):
        item = cls.query.filter_by(setting_key=key).first()
        return item.setting_value if item else default

    @classmethod
    def set_val(cls, key, value):
        item = cls.query.filter_by(setting_key=key).first()
        if not item:
            item = cls(setting_key=key, setting_value=str(value))
            db.session.add(item)
        else:
            item.setting_value = str(value)
        db.session.commit()
