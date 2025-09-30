# دليل المطورين - نظام الترجمة الإنجليزية-العربية

## مقدمة

مرحباً بك في دليل المطورين لنظام الترجمة الإنجليزية-العربية عالي الأداء. هذا الدليل مصمم لمساعدة المطورين على فهم بنية النظام، المساهمة في تطويره، وتوسيع وظائفه. سواء كنت مطوراً جديداً يريد المساهمة أو مطوراً متقدماً يريد تخصيص النظام، ستجد هنا جميع المعلومات التقنية اللازمة.

## البنية العامة للمشروع

### هيكل المجلدات
```
translation-system/
├── src/                          # الكود المصدري الرئيسي
│   ├── main.py                   # نقطة دخول التطبيق
│   ├── models/                   # نماذج قاعدة البيانات
│   │   ├── __init__.py
│   │   ├── user.py              # نموذج المستخدم وإعداد قاعدة البيانات
│   │   └── dictionary.py        # نموذج القاموس وسجلات البحث
│   ├── routes/                   # مسارات API
│   │   ├── __init__.py
│   │   ├── user.py              # مسارات المستخدمين
│   │   └── translation.py       # مسارات الترجمة
│   ├── services/                 # طبقة الخدمات
│   │   ├── __init__.py
│   │   ├── dictionary_service.py # خدمة القاموس
│   │   ├── cache_service.py      # خدمة التخزين المؤقت
│   │   └── translation_engine.py # محرك الترجمة الرئيسي
│   ├── utils/                    # أدوات مساعدة
│   │   ├── __init__.py
│   │   └── data_importer.py      # أداة استيراد البيانات
│   ├── database/                 # ملفات قاعدة البيانات
│   │   └── app.db               # قاعدة بيانات SQLite
│   └── static/                   # الملفات الثابتة
├── tests/                        # اختبارات الوحدة والتكامل
│   ├── __init__.py
│   └── test_translation_engine.py
├── docs/                         # الوثائق
├── requirements.txt              # متطلبات Python
├── README.md                     # دليل المشروع الأساسي
├── api_documentation.md          # توثيق API
├── DEPLOYMENT_GUIDE.md          # دليل النشر
├── performance_test.py          # اختبارات الأداء
└── sample_data.json             # بيانات عينة للاختبار
```

### المعمارية التقنية

#### نمط المعمارية
النظام يتبع نمط **Layered Architecture** مع فصل واضح للمسؤوليات:

1. **طبقة العرض (Presentation Layer)**: Flask Routes
2. **طبقة منطق الأعمال (Business Logic Layer)**: Translation Engine
3. **طبقة الخدمات (Service Layer)**: Dictionary & Cache Services
4. **طبقة البيانات (Data Layer)**: SQLAlchemy Models

#### مخطط تدفق البيانات
```
HTTP Request → Flask Route → Translation Engine → Dictionary Service → Database
                    ↓              ↓                    ↓
              Cache Service ← Business Logic ← Data Processing
                    ↓
              HTTP Response
```

## إعداد بيئة التطوير

### المتطلبات الأساسية
- Python 3.8+ (Python 3.11 موصى به)
- Git
- محرر نصوص أو IDE (VS Code, PyCharm موصى بهما)
- SQLite Browser (اختياري لفحص قاعدة البيانات)

### إعداد البيئة المحلية

#### 1. استنساخ المشروع
```bash
git clone https://github.com/Alqudimi/Translation-System.git
cd translation-system
```

#### 2. إنشاء البيئة الافتراضية
```bash
# إنشاء البيئة الافتراضية
python3 -m venv venv

# تفعيل البيئة الافتراضية
# على Linux/macOS:
source venv/bin/activate
# على Windows:
venv\\Scripts\\activate
```

#### 3. تثبيت المتطلبات
```bash
# تحديث pip
pip install --upgrade pip

# تثبيت متطلبات الإنتاج
pip install -r requirements.txt

# تثبيت أدوات التطوير الإضافية
pip install pytest pytest-cov flake8 black isort mypy
```

#### 4. إعداد قاعدة البيانات للتطوير
```bash
# إنشاء قاعدة البيانات
python -c "
from src.main import app
from src.models.dictionary import db
with app.app_context():
    db.create_all()
    print('تم إنشاء قاعدة البيانات بنجاح')
"

# إضافة بيانات تطوير
python -c "
from src.utils.data_importer import DataImporter
DataImporter.create_sample_data('dev_data.json', 100)
"

python -c "
import sys
sys.path.insert(0, '.')
from src.utils.data_importer import DataImporter
from src.main import app
with app.app_context():
    imported = DataImporter.import_from_json('dev_data.json')
    print(f'تم استيراد {imported} إدخال للتطوير')
"
```

#### 5. تشغيل الخادم للتطوير
```bash
# تشغيل في وضع التطوير
export FLASK_ENV=development
export FLASK_DEBUG=1
python src/main.py
```

### إعداد IDE

#### VS Code
إنشاء ملف `.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "python.sortImports.args": ["--profile", "black"],
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
        "source.organizeImports": true
    }
}
```

إنشاء ملف `.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Flask Development",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/src/main.py",
            "env": {
                "FLASK_ENV": "development",
                "FLASK_DEBUG": "1"
            },
            "console": "integratedTerminal"
        }
    ]
}
```

#### PyCharm
1. فتح المشروع في PyCharm
2. تعيين Python Interpreter إلى `./venv/bin/python`
3. تفعيل Code Style: Black
4. إعداد Run Configuration للـ Flask app

## فهم الكود المصدري

### 1. نقطة الدخول الرئيسية (src/main.py)

```python
from flask import Flask, send_from_directory
from src.models.user import db
from src.models.dictionary import DictionaryEntry, SearchLog
from src.routes.user import user_bp
from src.routes.translation import translation_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))

# إعدادات التطبيق
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# تهيئة قاعدة البيانات
db.init_app(app)

# تسجيل المسارات (Blueprints)
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(translation_bp, url_prefix='/api')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
```

### 2. نماذج قاعدة البيانات (src/models/)

#### نموذج القاموس (dictionary.py)
```python
from src.models.user import db
from datetime import datetime

class DictionaryEntry(db.Model):
    """نموذج إدخال القاموس"""
    __tablename__ = 'dictionary_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    english_word = db.Column(db.String(255), nullable=False, index=True, unique=True)
    arabic_translation = db.Column(db.Text, nullable=False, index=True)
    pronunciation = db.Column(db.String(255), nullable=True)
    part_of_speech = db.Column(db.String(50), nullable=True)
    examples = db.Column(db.Text, nullable=True)  # JSON string
    frequency_score = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """تحويل الكائن إلى قاموس Python"""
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
```

### 3. محرك الترجمة (src/services/translation_engine.py)

#### الهيكل الأساسي
```python
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import time
import re

@dataclass
class TranslationResult:
    """نتيجة عملية الترجمة"""
    original_text: str
    translated_text: str
    translation_type: str  # 'exact', 'fuzzy', 'partial', 'not_found'
    confidence_score: float  # 0.0 to 1.0
    suggestions: List[Dict[str, Any]]
    processing_time_ms: float
    cached: bool = False

class TranslationEngine:
    """محرك الترجمة الرئيسي"""
    
    def __init__(self):
        self.dictionary_service = DictionaryService()
        self.cache_service = cache_service
        self.fuzzy_threshold = 0.7
        self.max_suggestions = 5
    
    def translate(self, text: str, source_lang: str = 'en', target_lang: str = 'ar') -> TranslationResult:
        """الدالة الرئيسية للترجمة"""
        start_time = time.time()
        
        # تنظيف النص
        cleaned_text = self._preprocess_text(text)
        
        # تحديد نوع الترجمة
        if source_lang == 'en' and target_lang == 'ar':
            result = self._translate_english_to_arabic(cleaned_text)
        elif source_lang == 'ar' and target_lang == 'en':
            result = self._translate_arabic_to_english(cleaned_text)
        else:
            raise ValueError(f"زوج اللغات غير مدعوم: {source_lang} -> {target_lang}")
        
        # حساب وقت المعالجة
        result.processing_time_ms = (time.time() - start_time) * 1000
        
        return result
```

#### خوارزميات البحث
```python
def _try_exact_translation(self, word: str) -> Optional[TranslationResult]:
    """البحث الدقيق"""
    # التحقق من التخزين المؤقت
    cached_result = self.cache_service.get_translation(word)
    if cached_result:
        result = TranslationResult(**cached_result)
        result.cached = True
        return result
    
    # البحث في قاعدة البيانات
    entry = self.dictionary_service.get_exact_translation(word)
    if entry:
        result = TranslationResult(
            original_text=word,
            translated_text=entry.arabic_translation,
            translation_type='exact',
            confidence_score=1.0,
            suggestions=[],
            processing_time_ms=0.0
        )
        
        # حفظ في التخزين المؤقت
        self.cache_service.set_translation(word, result.__dict__)
        return result
    
    return None

def _try_fuzzy_translation(self, word: str) -> Optional[TranslationResult]:
    """البحث التقريبي باستخدام Levenshtein Distance"""
    fuzzy_results = self.dictionary_service.search_fuzzy(
        word, self.fuzzy_threshold, self.max_suggestions
    )
    
    if fuzzy_results:
        best_match = fuzzy_results[0]
        similarity = self._calculate_similarity(word, best_match.english_word)
        
        suggestions = [entry.to_dict() for entry in fuzzy_results[1:]]
        
        return TranslationResult(
            original_text=word,
            translated_text=best_match.arabic_translation,
            translation_type='fuzzy',
            confidence_score=similarity,
            suggestions=suggestions,
            processing_time_ms=0.0
        )
    
    return None
```

### 4. خدمة القاموس (src/services/dictionary_service.py)

#### العمليات الأساسية
```python
class DictionaryService:
    """خدمة إدارة القاموس"""
    
    @staticmethod
    def get_exact_translation(word: str) -> Optional[DictionaryEntry]:
        """الحصول على ترجمة دقيقة"""
        return DictionaryEntry.query.filter_by(
            english_word=word.lower()
        ).first()
    
    @staticmethod
    def search_fuzzy(word: str, threshold: float = 0.6, limit: int = 5) -> List[DictionaryEntry]:
        """البحث التقريبي"""
        all_entries = DictionaryEntry.query.all()
        matches = []
        
        for entry in all_entries:
            similarity = DictionaryService._calculate_levenshtein_similarity(
                word.lower(), entry.english_word.lower()
            )
            
            if similarity >= threshold:
                matches.append((entry, similarity))
        
        # ترتيب حسب التشابه
        matches.sort(key=lambda x: x[1], reverse=True)
        
        return [match[0] for match in matches[:limit]]
    
    @staticmethod
    def _calculate_levenshtein_similarity(s1: str, s2: str) -> float:
        """حساب التشابه باستخدام Levenshtein Distance"""
        if len(s1) == 0:
            return 0.0 if len(s2) > 0 else 1.0
        if len(s2) == 0:
            return 0.0
        
        # مصفوفة المسافات
        matrix = [[0] * (len(s2) + 1) for _ in range(len(s1) + 1)]
        
        # تهيئة المصفوفة
        for i in range(len(s1) + 1):
            matrix[i][0] = i
        for j in range(len(s2) + 1):
            matrix[0][j] = j
        
        # حساب المسافات
        for i in range(1, len(s1) + 1):
            for j in range(1, len(s2) + 1):
                cost = 0 if s1[i-1] == s2[j-1] else 1
                matrix[i][j] = min(
                    matrix[i-1][j] + 1,      # حذف
                    matrix[i][j-1] + 1,      # إدراج
                    matrix[i-1][j-1] + cost  # استبدال
                )
        
        # تحويل المسافة إلى نسبة تشابه
        max_len = max(len(s1), len(s2))
        distance = matrix[len(s1)][len(s2)]
        similarity = 1.0 - (distance / max_len)
        
        return similarity
```

### 5. خدمة التخزين المؤقت (src/services/cache_service.py)

#### تنفيذ LRU Cache
```python
from collections import OrderedDict
from typing import Any, Optional
import time
import threading

class LRUCache:
    """تنفيذ LRU Cache مع TTL"""
    
    def __init__(self, max_size: int = 1000, ttl_seconds: int = 3600):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.cache = OrderedDict()
        self.timestamps = {}
        self.lock = threading.RLock()
        
        # إحصائيات
        self.hit_count = 0
        self.miss_count = 0
    
    def get(self, key: str) -> Optional[Any]:
        """الحصول على قيمة من التخزين المؤقت"""
        with self.lock:
            current_time = time.time()
            
            if key in self.cache:
                # التحقق من انتهاء الصلاحية
                if current_time - self.timestamps[key] > self.ttl_seconds:
                    del self.cache[key]
                    del self.timestamps[key]
                    self.miss_count += 1
                    return None
                
                # نقل العنصر إلى النهاية (most recently used)
                value = self.cache.pop(key)
                self.cache[key] = value
                self.hit_count += 1
                return value
            
            self.miss_count += 1
            return None
    
    def set(self, key: str, value: Any) -> None:
        """حفظ قيمة في التخزين المؤقت"""
        with self.lock:
            current_time = time.time()
            
            if key in self.cache:
                # تحديث القيمة الموجودة
                self.cache.pop(key)
            elif len(self.cache) >= self.max_size:
                # إزالة العنصر الأقل استخداماً
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
                del self.timestamps[oldest_key]
            
            self.cache[key] = value
            self.timestamps[key] = current_time
    
    def get_statistics(self) -> dict:
        """الحصول على إحصائيات التخزين المؤقت"""
        total_requests = self.hit_count + self.miss_count
        hit_rate = (self.hit_count / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
            'hit_count': self.hit_count,
            'miss_count': self.miss_count,
            'hit_rate_percentage': hit_rate,
            'ttl_seconds': self.ttl_seconds
        }
```

## إضافة ميزات جديدة

### 1. إضافة endpoint جديد

#### إنشاء route جديد
```python
# في src/routes/translation.py
@translation_bp.route('/advanced-search', methods=['POST'])
@cross_origin()
def advanced_search():
    """بحث متقدم مع فلاتر متعددة"""
    try:
        data = request.get_json()
        
        # التحقق من صحة البيانات
        if not data:
            return jsonify({'error': 'لم يتم تقديم بيانات البحث', 'success': False}), 400
        
        # استخراج معاملات البحث
        query = data.get('query', '').strip()
        part_of_speech = data.get('part_of_speech')
        min_frequency = data.get('min_frequency', 0)
        limit = data.get('limit', 20)
        
        # تنفيذ البحث المتقدم
        results = DictionaryService.advanced_search(
            query=query,
            part_of_speech=part_of_speech,
            min_frequency=min_frequency,
            limit=limit
        )
        
        return jsonify({
            'success': True,
            'results': [entry.to_dict() for entry in results],
            'count': len(results)
        })
        
    except Exception as e:
        return jsonify({'error': f'خطأ في البحث المتقدم: {str(e)}', 'success': False}), 500
```

#### إضافة الدالة في الخدمة
```python
# في src/services/dictionary_service.py
@staticmethod
def advanced_search(query: str, part_of_speech: str = None, 
                   min_frequency: int = 0, limit: int = 20) -> List[DictionaryEntry]:
    """بحث متقدم مع فلاتر"""
    query_obj = DictionaryEntry.query
    
    # فلتر النص
    if query:
        query_obj = query_obj.filter(
            DictionaryEntry.english_word.contains(query.lower())
        )
    
    # فلتر نوع الكلمة
    if part_of_speech:
        query_obj = query_obj.filter(
            DictionaryEntry.part_of_speech == part_of_speech
        )
    
    # فلتر الشيوع
    if min_frequency > 0:
        query_obj = query_obj.filter(
            DictionaryEntry.frequency_score >= min_frequency
        )
    
    # ترتيب وتحديد العدد
    return query_obj.order_by(
        DictionaryEntry.frequency_score.desc()
    ).limit(limit).all()
```

### 2. إضافة نموذج قاعدة بيانات جديد

```python
# في src/models/dictionary.py
class UserFavorites(db.Model):
    """نموذج المفضلة للمستخدمين"""
    __tablename__ = 'user_favorites'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, index=True)
    dictionary_entry_id = db.Column(db.Integer, db.ForeignKey('dictionary_entries.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقة مع القاموس
    dictionary_entry = db.relationship('DictionaryEntry', backref='favorites')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'dictionary_entry': self.dictionary_entry.to_dict(),
            'created_at': self.created_at.isoformat()
        }
```

### 3. إضافة خدمة جديدة

```python
# إنشاء ملف src/services/analytics_service.py
from collections import defaultdict
from datetime import datetime, timedelta
from src.models.dictionary import SearchLog, DictionaryEntry

class AnalyticsService:
    """خدمة التحليلات والإحصائيات"""
    
    @staticmethod
    def get_popular_searches(days: int = 7, limit: int = 10) -> List[dict]:
        """الحصول على أكثر عمليات البحث شيوعاً"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        # استعلام قاعدة البيانات
        searches = SearchLog.query.filter(
            SearchLog.timestamp >= since_date,
            SearchLog.found == True
        ).all()
        
        # تجميع النتائج
        search_counts = defaultdict(int)
        for search in searches:
            search_counts[search.search_term] += 1
        
        # ترتيب وتحديد العدد
        popular_searches = sorted(
            search_counts.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:limit]
        
        return [
            {'term': term, 'count': count} 
            for term, count in popular_searches
        ]
    
    @staticmethod
    def get_performance_metrics(days: int = 7) -> dict:
        """الحصول على مقاييس الأداء"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        searches = SearchLog.query.filter(
            SearchLog.timestamp >= since_date
        ).all()
        
        if not searches:
            return {'error': 'لا توجد بيانات للفترة المحددة'}
        
        # حساب المقاييس
        total_searches = len(searches)
        successful_searches = sum(1 for s in searches if s.found)
        response_times = [s.response_time_ms for s in searches if s.response_time_ms]
        
        return {
            'total_searches': total_searches,
            'successful_searches': successful_searches,
            'success_rate': (successful_searches / total_searches) * 100,
            'average_response_time': sum(response_times) / len(response_times) if response_times else 0,
            'period_days': days
        }
```

## اختبار الكود

### 1. كتابة اختبارات الوحدة

```python
# في tests/test_new_feature.py
import unittest
from src.services.analytics_service import AnalyticsService
from src.models.dictionary import SearchLog, db
from src.main import app

class TestAnalyticsService(unittest.TestCase):
    
    def setUp(self):
        self.app = app
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        
        db.create_all()
        
        # إضافة بيانات اختبار
        self._add_test_search_logs()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def _add_test_search_logs(self):
        """إضافة سجلات بحث للاختبار"""
        test_logs = [
            SearchLog(search_term='hello', search_type='exact', found=True, response_time_ms=5.0),
            SearchLog(search_term='world', search_type='exact', found=True, response_time_ms=3.0),
            SearchLog(search_term='hello', search_type='exact', found=True, response_time_ms=4.0),
            SearchLog(search_term='test', search_type='fuzzy', found=False, response_time_ms=10.0),
        ]
        
        for log in test_logs:
            db.session.add(log)
        db.session.commit()
    
    def test_get_popular_searches(self):
        """اختبار الحصول على عمليات البحث الشائعة"""
        popular = AnalyticsService.get_popular_searches(limit=5)
        
        self.assertIsInstance(popular, list)
        self.assertGreater(len(popular), 0)
        
        # التحقق من أن 'hello' هو الأكثر شيوعاً
        self.assertEqual(popular[0]['term'], 'hello')
        self.assertEqual(popular[0]['count'], 2)
    
    def test_get_performance_metrics(self):
        """اختبار مقاييس الأداء"""
        metrics = AnalyticsService.get_performance_metrics()
        
        self.assertIsInstance(metrics, dict)
        self.assertIn('total_searches', metrics)
        self.assertIn('success_rate', metrics)
        
        self.assertEqual(metrics['total_searches'], 4)
        self.assertEqual(metrics['successful_searches'], 3)
        self.assertEqual(metrics['success_rate'], 75.0)
```

### 2. تشغيل الاختبارات

```bash
# تشغيل اختبار محدد
python -m pytest tests/test_new_feature.py -v

# تشغيل جميع الاختبارات
python -m pytest tests/ -v

# تشغيل مع تقرير التغطية
python -m pytest tests/ --cov=src --cov-report=html

# تشغيل اختبارات الأداء
python performance_test.py
```

## أفضل الممارسات

### 1. معايير الكود

#### تنسيق الكود
```bash
# استخدام Black لتنسيق الكود
black src/ tests/

# ترتيب الاستيرادات
isort src/ tests/

# فحص جودة الكود
flake8 src/ tests/

# فحص الأنواع
mypy src/
```

#### إرشادات التسمية
```python
# أسماء الفئات: PascalCase
class TranslationEngine:
    pass

# أسماء الدوال والمتغيرات: snake_case
def get_exact_translation(word: str) -> Optional[DictionaryEntry]:
    translation_result = None
    return translation_result

# الثوابت: UPPER_CASE
MAX_CACHE_SIZE = 5000
DEFAULT_FUZZY_THRESHOLD = 0.7
```

#### التوثيق
```python
def calculate_similarity(word1: str, word2: str) -> float:
    """
    حساب التشابه بين كلمتين باستخدام Levenshtein Distance.
    
    Args:
        word1 (str): الكلمة الأولى
        word2 (str): الكلمة الثانية
    
    Returns:
        float: نسبة التشابه بين 0.0 و 1.0
    
    Example:
        >>> calculate_similarity("hello", "helo")
        0.8
    """
    # تنفيذ الخوارزمية
    pass
```

### 2. إدارة الأخطاء

```python
import logging
from functools import wraps

# إعداد السجلات
logger = logging.getLogger(__name__)

def handle_exceptions(func):
    """ديكوريتر لمعالجة الأخطاء"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            logger.error(f"خطأ في القيمة في {func.__name__}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"خطأ غير متوقع في {func.__name__}: {str(e)}")
            raise
    return wrapper

@handle_exceptions
def risky_function():
    # كود قد يسبب أخطاء
    pass
```

### 3. الأداء والتحسين

#### تحسين استعلامات قاعدة البيانات
```python
# استخدام الفهارس
class DictionaryEntry(db.Model):
    english_word = db.Column(db.String(255), nullable=False, index=True)
    arabic_translation = db.Column(db.Text, nullable=False, index=True)

# استخدام eager loading
def get_entries_with_logs():
    return DictionaryEntry.query.options(
        db.joinedload(DictionaryEntry.search_logs)
    ).all()

# استخدام pagination للنتائج الكبيرة
def get_paginated_entries(page: int = 1, per_page: int = 50):
    return DictionaryEntry.query.paginate(
        page=page, per_page=per_page, error_out=False
    )
```

#### تحسين التخزين المؤقت
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def expensive_calculation(input_data: str) -> str:
    """دالة مكلفة حاسوبياً مع تخزين مؤقت"""
    # عمليات حاسوبية معقدة
    return result

# تنظيف التخزين المؤقت عند الحاجة
expensive_calculation.cache_clear()
```

## التكامل مع أدوات خارجية

### 1. إضافة دعم Redis

```python
# تثبيت Redis
pip install redis

# إعداد Redis في src/services/redis_cache.py
import redis
import json
from typing import Any, Optional

class RedisCache:
    """خدمة التخزين المؤقت باستخدام Redis"""
    
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0):
        self.redis_client = redis.Redis(host=host, port=port, db=db, decode_responses=True)
    
    def get(self, key: str) -> Optional[Any]:
        """الحصول على قيمة من Redis"""
        try:
            value = self.redis_client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            logger.error(f"خطأ في قراءة Redis: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """حفظ قيمة في Redis"""
        try:
            return self.redis_client.setex(
                key, ttl, json.dumps(value, ensure_ascii=False)
            )
        except Exception as e:
            logger.error(f"خطأ في كتابة Redis: {e}")
            return False
```

### 2. إضافة دعم PostgreSQL

```python
# تثبيت PostgreSQL driver
pip install psycopg2-binary

# تحديث إعدادات قاعدة البيانات
# في src/config.py
import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://username:password@localhost/translation_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

# إنشاء migration scripts
pip install Flask-Migrate

# في src/main.py
from flask_migrate import Migrate

migrate = Migrate(app, db)

# تشغيل migrations
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 3. إضافة مراقبة بـ Prometheus

```python
# تثبيت prometheus client
pip install prometheus-client

# في src/services/metrics.py
from prometheus_client import Counter, Histogram, generate_latest

# تعريف المقاييس
translation_requests = Counter('translation_requests_total', 'Total translation requests')
translation_duration = Histogram('translation_duration_seconds', 'Translation duration')

# في src/routes/translation.py
@translation_bp.route('/metrics')
def metrics():
    """نقطة نهاية لمقاييس Prometheus"""
    return generate_latest(), 200, {'Content-Type': 'text/plain; charset=utf-8'}

# استخدام المقاييس
@translation_bp.route('/translate', methods=['POST'])
def translate():
    translation_requests.inc()
    
    with translation_duration.time():
        # كود الترجمة
        result = translation_engine.translate(text)
    
    return jsonify(result.to_dict())
```

## نشر التحديثات

### 1. إعداد CI/CD

#### GitHub Actions
```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.11
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov flake8
    
    - name: Run tests
      run: |
        pytest tests/ --cov=src --cov-report=xml
    
    - name: Code quality check
      run: |
        flake8 src/ tests/
    
    - name: Upload coverage
      uses: codecov/codecov-action@v1

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - name: Deploy to production
      run: |
        # سكريبت النشر
        echo "Deploying to production..."
```

### 2. إدارة الإصدارات

```bash
# إنشاء tag جديد
git tag -a v1.2.0 -m "إصدار 1.2.0 - إضافة ميزة البحث المتقدم"
git push origin v1.2.0

# إنشاء release notes
cat > CHANGELOG.md << EOF
# سجل التغييرات

## [1.2.0] - 2023-12-01

### إضافات جديدة
- ميزة البحث المتقدم مع فلاتر متعددة
- دعم Redis للتخزين المؤقت
- مقاييس Prometheus للمراقبة

### تحسينات
- تحسين أداء البحث التقريبي بنسبة 25%
- تحديث واجهة API لتكون أكثر وضوحاً

### إصلاحات
- إصلاح مشكلة في التخزين المؤقت للنتائج الفارغة
- إصلاح خطأ في معالجة النصوص العربية الطويلة
EOF
```

## استكشاف الأخطاء الشائعة

### 1. مشاكل قاعدة البيانات

```python
# خطأ: "database is locked"
# الحل: استخدام connection pooling
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

engine = create_engine(
    'sqlite:///database/app.db',
    poolclass=StaticPool,
    pool_pre_ping=True,
    connect_args={
        'check_same_thread': False,
        'timeout': 20
    }
)
```

### 2. مشاكل الأداء

```python
# مراقبة الاستعلامات البطيئة
import time
from functools import wraps

def monitor_query_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        
        if execution_time > 0.1:  # أكثر من 100ms
            logger.warning(f"استعلام بطيء في {func.__name__}: {execution_time:.3f}s")
        
        return result
    return wrapper
```

### 3. مشاكل الذاكرة

```python
# مراقبة استخدام الذاكرة
import psutil
import gc

def check_memory_usage():
    """فحص استخدام الذاكرة"""
    process = psutil.Process()
    memory_info = process.memory_info()
    
    logger.info(f"استخدام الذاكرة: {memory_info.rss / 1024 / 1024:.2f} MB")
    
    if memory_info.rss > 500 * 1024 * 1024:  # أكثر من 500MB
        logger.warning("استخدام ذاكرة عالي، تشغيل garbage collector")
        gc.collect()
```

## الخلاصة

هذا الدليل يوفر أساساً قوياً للمطورين الذين يريدون المساهمة في تطوير نظام الترجمة أو توسيع وظائفه. تذكر دائماً:

1. **اتبع معايير الكود** المحددة في المشروع
2. **اكتب اختبارات** لجميع الميزات الجديدة
3. **وثق الكود** بوضوح ودقة
4. **راقب الأداء** وحسن الكود عند الحاجة
5. **تعامل مع الأخطاء** بشكل مناسب

للحصول على مساعدة إضافية، لا تتردد في فتح issue في GitHub أو التواصل مع فريق التطوير.

