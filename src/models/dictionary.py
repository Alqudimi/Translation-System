from src.models.user import db
from datetime import datetime, timezone

class DictionaryEntry(db.Model):
    """
    نموذج قاعدة البيانات لإدخالات القاموس الإنجليزي-العربي
    """
    __tablename__ = 'dictionary_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    english_word = db.Column(db.String(255), nullable=False, index=True, unique=True)
    arabic_translation = db.Column(db.Text, nullable=False, index=True)
    pronunciation = db.Column(db.String(255), nullable=True)
    part_of_speech = db.Column(db.String(50), nullable=True)  # اسم، فعل، صفة، إلخ
    examples = db.Column(db.Text, nullable=True)  # أمثلة على الاستخدام (JSON string)
    frequency_score = db.Column(db.Integer, default=0)  # نقاط الشيوع للتخزين المؤقت
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<DictionaryEntry {self.english_word}: {self.arabic_translation}>'
    
    def to_dict(self):
        """تحويل الكائن إلى قاموس Python للاستخدام في API"""
        return {
            'id': self.id,
            'english_word': self.english_word,
            'arabic_translation': self.arabic_translation,
            'pronunciation': self.pronunciation,
            'part_of_speech': self.part_of_speech,
            'examples': self.examples,
            'frequency_score': self.frequency_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class SearchLog(db.Model):
    """
    نموذج لتسجيل عمليات البحث لتحليل الأداء وتحسين التخزين المؤقت
    """
    __tablename__ = 'search_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    search_term = db.Column(db.String(255), nullable=False, index=True)
    search_type = db.Column(db.String(50), nullable=False)  # 'exact', 'fuzzy', 'prefix'
    found = db.Column(db.Boolean, nullable=False)
    response_time_ms = db.Column(db.Float, nullable=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    
    def __repr__(self):
        return f'<SearchLog {self.search_term}: {self.found}>'

