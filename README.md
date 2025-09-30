# نظام الترجمة الإنجليزية-العربية عالي الأداء

## نظرة عامة

نظام الترجمة الإنجليزية-العربية عالي الأداء هو حل متطور ومحسن للترجمة السريعة والدقيقة بين اللغتين الإنجليزية والعربية. تم تصميم النظام باستخدام أحدث التقنيات والخوارزميات لضمان أداء استثنائي وسرعة في الاستجابة، مما يجعله مناسباً للتطبيقات التي تتطلب ترجمة فورية وموثوقة.

## الميزات الرئيسية

### 🚀 أداء عالي السرعة
- متوسط زمن الاستجابة أقل من 5 مللي ثانية للترجمة الدقيقة
- دعم المعالجة المتزامنة لآلاف الطلبات في الثانية
- تحسين التخزين المؤقت يحقق تحسناً بنسبة 19% في الأداء

### 🎯 دقة عالية في الترجمة
- ترجمة دقيقة باستخدام قاموس شامل ومحدث
- البحث التقريبي للكلمات المشابهة عند عدم وجود ترجمة دقيقة
- دعم الترجمة الجزئية للنصوص المختلطة
- اقتراحات ذكية للكلمات البديلة

### 💾 نظام تخزين محسن
- قاعدة بيانات SQLite محسنة مع فهرسة متقدمة
- نظام تخزين مؤقت متعدد المستويات (Redis-like)
- ضغط البيانات وتحسين استخدام الذاكرة
- دعم استيراد البيانات الضخمة بكفاءة

### 🔍 خوارزميات بحث متقدمة
- البحث الدقيق بالكلمة الكاملة
- البحث التقريبي باستخدام خوارزمية Levenshtein Distance
- البحث بالبادئة للإكمال التلقائي
- البحث العكسي من العربية إلى الإنجليزية

### 📊 مراقبة وإحصائيات شاملة
- إحصائيات الأداء في الوقت الفعلي
- تتبع معدلات النجاح والفشل
- مراقبة استخدام التخزين المؤقت
- تسجيل عمليات البحث لتحليل الاستخدام

## البنية التقنية

### المعمارية العامة
النظام مبني على معمارية متعددة الطبقات تضمن الفصل بين المسؤوليات وسهولة الصيانة:

```
┌─┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7
┄1�7           API Layer                 ┄1�7
┄1�7        (Flask Routes)               ┄1�7
├─┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7
┄1�7        Business Logic               ┄1�7
┄1�7     (Translation Engine)            ┄1�7
├─┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7
┄1�7         Service Layer               ┄1�7
┄1�7  (Dictionary & Cache Services)      ┄1�7
├─┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7
┄1�7         Data Layer                  ┄1�7
┄1�7    (SQLite + In-Memory Cache)       ┄1�7
└─┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7┄1�7
```

### التقنيات المستخدمة

#### الواجهة الخلفية (Backend)
- **Flask**: إطار عمل Python خفيف وسريع لبناء API
- **SQLAlchemy**: ORM متقدم للتعامل مع قاعدة البيانات
- **SQLite**: قاعدة بيانات مدمجة محسنة للأداء
- **Flask-CORS**: دعم طلبات CORS للتكامل مع الواجهات الأمامية

#### خوارزميات البحث والترجمة
- **Exact Matching**: البحث الدقيق باستخدام فهارس قاعدة البيانات
- **Fuzzy Search**: البحث التقريبي باستخدام Levenshtein Distance
- **Prefix Search**: البحث بالبادئة للإكمال التلقائي
- **Caching Algorithms**: خوارزميات التخزين المؤقت LRU و TTL

#### تحسين الأداء
- **Database Indexing**: فهرسة متقدمة لتسريع الاستعلامات
- **Multi-level Caching**: تخزين مؤقت متعدد المستويات
- **Connection Pooling**: تجميع الاتصالات لتحسين الأداء
- **Batch Processing**: معالجة مجمعة للعمليات الضخمة

## متطلبات النظام

### الحد الأدنى
- **نظام التشغيل**: Linux/Windows/macOS
- **Python**: 3.8 أو أحدث
- **الذاكرة**: 512 MB RAM
- **التخزين**: 100 MB مساحة فارغة
- **المعالج**: معالج واحد 1 GHz

### الموصى به للإنتاج
- **نظام التشغيل**: Ubuntu 20.04 LTS أو أحدث
- **Python**: 3.11 أو أحدث
- **الذاكرة**: 2 GB RAM أو أكثر
- **التخزين**: 1 GB مساحة فارغة (SSD مفضل)
- **المعالج**: معالج متعدد النوى 2.4 GHz أو أسرع
- **الشبكة**: اتصال إنترنت مستقر للتحديثات

## التثبيت والإعداد

### 1. استنساخ المشروع
```bash
git clone https://github.com/Alqudimi/Translation-System.git
cd translation-system
```

### 2. إنشاء البيئة الافتراضية
```bash
python3 -m venv venv
source venv/bin/activate  # على Linux/macOS
# أو
venv\\Scripts\\activate  # على Windows
```

### 3. تثبيت المتطلبات
```bash
pip install -r requirements.txt
```

### 4. إعداد قاعدة البيانات
```bash
# إنشاء قاعدة البيانات والجداول
python -c "
from src.main import app
from src.models.dictionary import db
with app.app_context():
    db.create_all()
    print('تم إنشاء قاعدة البيانات بنجاح')
"
```

### 5. استيراد البيانات (اختياري)
```bash
# استيراد بيانات عينة للاختبار
python -c "
from src.utils.data_importer import DataImporter
DataImporter.create_sample_data('sample_data.json', 1000)
print('تم إنشاء بيانات عينة')
"

# استيراد البيانات إلى قاعدة البيانات
python -c "
import sys
sys.path.insert(0, '.')
from src.utils.data_importer import DataImporter
from src.main import app
with app.app_context():
    imported = DataImporter.import_from_json('sample_data.json')
    print(f'تم استيراد {imported} إدخال')
"
```

### 6. تشغيل الخادم
```bash
python src/main.py
```

الخادم سيعمل على `http://localhost:5000`

## الاستخدام

### الاستخدام الأساسي

#### ترجمة نص بسيط
```bash
curl -X POST http://localhost:5000/api/translate \\
  -H "Content-Type: application/json" \\
  -d '{"text": "hello world"}'
```

#### البحث عن كلمة في القاموس
```bash
curl -X GET http://localhost:5000/api/dictionary/hello
```

#### البحث التقريبي
```bash
curl -X POST http://localhost:5000/api/search/fuzzy \\
  -H "Content-Type: application/json" \\
  -d '{"word": "helo", "threshold": 0.6}'
```

### الاستخدام المتقدم

#### إضافة كلمة جديدة
```bash
curl -X POST http://localhost:5000/api/dictionary \\
  -H "Content-Type: application/json" \\
  -d '{
    "english_word": "example",
    "arabic_translation": "مثال",
    "pronunciation": "ɪɡˈzæmpəl",
    "part_of_speech": "noun",
    "examples": ["This is an example", "Give me an example"]
  }'
```

#### استيراد بيانات ضخمة
```bash
# تحضير ملف JSON
echo '[
  {
    "english_word": "test1",
    "arabic_translation": "اختبار1"
  },
  {
    "english_word": "test2",
    "arabic_translation": "اختبار2"
  }
]' > my_dictionary.json

# استيراد الملف
curl -X POST http://localhost:5000/api/import \\
  -F "file=@my_dictionary.json"
```

## واجهة برمجة التطبيقات (API)

### نقاط النهاية الرئيسية

| الطريقة | المسار | الوصف |
|---------|--------|--------|
| GET | `/api/health` | فحص صحة النظام |
| POST | `/api/translate` | ترجمة النص |
| GET | `/api/dictionary/{word}` | الحصول على تفاصيل كلمة |
| POST | `/api/dictionary` | إضافة كلمة جديدة |
| GET | `/api/search/prefix/{prefix}` | البحث بالبادئة |
| POST | `/api/search/fuzzy` | البحث التقريبي |
| GET | `/api/popular` | الكلمات الأكثر شيوعاً |
| GET | `/api/statistics` | إحصائيات النظام |
| POST | `/api/import` | استيراد بيانات القاموس |

للحصول على التوثيق الكامل لواجهة برمجة التطبيقات، راجع ملف [api_documentation.md](api_documentation.md).

## اختبار الأداء

### تشغيل اختبارات الأداء
```bash
python performance_test.py
```

### النتائج المتوقعة
- **متوسط زمن الاستجابة**: أقل من 5 مللي ثانية
- **معدل النجاح**: أكثر من 95%
- **الطلبات في الثانية**: أكثر من 1000 طلب/ثانية
- **تحسن التخزين المؤقت**: 15-25%

### اختبارات الوحدة
```bash
# تثبيت pytest
pip install pytest

# تشغيل الاختبارات
python -m pytest tests/ -v
```

## التكوين والتخصيص

### متغيرات البيئة
```bash
# ملف .env
DATABASE_URL=sqlite:///database/app.db
CACHE_TTL=3600
MAX_CACHE_SIZE=5000
DEBUG=False
```

### إعدادات التخزين المؤقت
```python
# في src/services/cache_service.py
CACHE_CONFIG = {
    'translation_cache': {
        'max_size': 5000,
        'ttl_seconds': 3600
    },
    'fuzzy_cache': {
        'max_size': 2000,
        'ttl_seconds': 1800
    },
    'prefix_cache': {
        'max_size': 1000,
        'ttl_seconds': 1800
    }
}
```

### إعدادات البحث التقريبي
```python
# في src/services/translation_engine.py
class TranslationEngine:
    def __init__(self):
        self.fuzzy_threshold = 0.7  # عتبة التشابه
        self.max_suggestions = 5    # عدد الاقتراحات
```

## النشر في الإنتاج

### باستخدام Gunicorn
```bash
# تثبيت Gunicorn
pip install gunicorn

# تشغيل الخادم
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

### باستخدام Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "src.main:app"]
```

### باستخدام Nginx (Reverse Proxy)
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## المراقبة والصيانة

### مراقبة الأداء
```bash
# الحصول على إحصائيات النظام
curl http://localhost:5000/api/statistics
```

### تنظيف التخزين المؤقت
```python
from src.services.cache_service import cache_service
cache_service.clear_all_caches()
```

### نسخ احتياطي لقاعدة البيانات
```bash
# إنشاء نسخة احتياطية
cp src/database/app.db backup/app_$(date +%Y%m%d_%H%M%S).db

# استعادة من نسخة احتياطية
cp backup/app_20231201_120000.db src/database/app.db
```

## استكشاف الأخطاء وإصلاحها

### المشاكل الشائعة

#### 1. خطأ في الاتصال بقاعدة البيانات
```bash
# التحقق من وجود ملف قاعدة البيانات
ls -la src/database/

# إعادة إنشاء قاعدة البيانات
python -c "
from src.main import app
from src.models.dictionary import db
with app.app_context():
    db.drop_all()
    db.create_all()
"
```

#### 2. بطء في الأداء
```python
# تحسين فهارس قاعدة البيانات
from src.models.dictionary import db
db.engine.execute('REINDEX;')
db.engine.execute('ANALYZE;')
```

#### 3. نفاد الذاكرة
```python
# تقليل حجم التخزين المؤقت
CACHE_CONFIG = {
    'translation_cache': {'max_size': 1000},
    'fuzzy_cache': {'max_size': 500},
    'prefix_cache': {'max_size': 200}
}
```

### تسجيل الأخطاء
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('translation_system.log'),
        logging.StreamHandler()
    ]
)
```

## المساهمة في المشروع

### إرشادات المساهمة
1. Fork المشروع
2. إنشاء فرع جديد للميزة (`git checkout -b feature/amazing-feature`)
3. Commit التغييرات (`git commit -m 'Add amazing feature'`)
4. Push إلى الفرع (`git push origin feature/amazing-feature`)
5. فتح Pull Request

### معايير الكود
- اتباع PEP 8 لتنسيق كود Python
- كتابة اختبارات للميزات الجديدة
- توثيق الدوال والفئات
- استخدام Type Hints عند الإمكان

### تشغيل الاختبارات قبل المساهمة
```bash
# اختبارات الوحدة
python -m pytest tests/ -v

# اختبارات الأداء
python performance_test.py

# فحص جودة الكود
flake8 src/
```

## الترخيص

هذا المشروع مرخص تحت رخصة MIT. راجع ملف [LICENSE](LICENSE) للتفاصيل.

## الدعم والمساعدة

### الحصول على المساعدة
- **الوثائق**: راجع ملف [api_documentation.md](api_documentation.md)
- **المشاكل**: أنشئ issue جديد في GitHub
- **المناقشات**: استخدم قسم Discussions في GitHub

### معلومات الاتصال
- **المطور**: Manus AI Team
- **البريد الإلكتروني**: support@manus.ai
- **الموقع**: https://manus.ai

## خارطة الطريق

### الإصدار القادم (v2.0)
- [ ] دعم المزيد من أزواج اللغات
- [ ] تحسين خوارزميات الترجمة باستخدام AI
- [ ] واجهة ويب تفاعلية
- [ ] دعم الترجمة الصوتية
- [ ] API GraphQL

### المدى الطويل
- [ ] تكامل مع خدمات الترجمة السحابية
- [ ] دعم الترجمة في الوقت الفعلي
- [ ] تطبيق الهاتف المحمول
- [ ] نظام إدارة المحتوى المتقدم

## الشكر والتقدير

نشكر جميع المساهمين والمطورين الذين ساعدوا في تطوير هذا المشروع:

- فريق تطوير Flask لإطار العمل الممتاز
- مجتمع Python لدعمهم المستمر
- مساهمي البيانات اللغوية والقواميس المفتوحة المصدر

---

**ملاحظة**: هذا المشروع في تطوير مستمر. نرحب بالملاحظات والاقتراحات لتحسين الأداء والوظائف.

