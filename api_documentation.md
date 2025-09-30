# توثيق واجهة برمجة التطبيقات - نظام الترجمة الإنجليزية-العربية

## نظرة عامة

هذا التوثيق يصف واجهة برمجة التطبيقات (API) لنظام الترجمة عالي الأداء بين اللغتين الإنجليزية والعربية. النظام مبني باستخدام Flask ويوفر ترجمة سريعة ودقيقة باستخدام قاموس ضخم مع تقنيات التخزين المؤقت المتقدمة.

## عنوان الخادم الأساسي

```
http://localhost:5000/api
```

## المصادقة

حالياً، لا يتطلب النظام مصادقة. جميع نقاط النهاية متاحة للوصول العام.

## نقاط النهاية (Endpoints)

### 1. فحص صحة النظام

**GET** `/health`

فحص حالة النظام والتأكد من عمله بشكل صحيح.

**الاستجابة:**
```json
{
  "success": true,
  "status": "healthy",
  "message": "خدمة الترجمة تعمل بشكل طبيعي",
  "test_translation": {
    "input": "hello",
    "output": "مرحبا",
    "type": "exact"
  }
}
```

### 2. ترجمة النص

**POST** `/translate`

ترجمة نص من لغة إلى أخرى.

**طلب البيانات:**
```json
{
  "text": "hello world",
  "source_lang": "en",
  "target_lang": "ar"
}
```

**المعاملات:**
- `text` (مطلوب): النص المراد ترجمته
- `source_lang` (اختياري): لغة المصدر (افتراضي: "en")
- `target_lang` (اختياري): اللغة المستهدفة (افتراضي: "ar")

**الاستجابة:**
```json
{
  "success": true,
  "original_text": "hello world",
  "translated_text": "مرحبا عالم",
  "translation_type": "exact",
  "confidence_score": 1.0,
  "suggestions": [],
  "processing_time_ms": 5.2,
  "cached": false
}
```

**أنواع الترجمة:**
- `exact`: ترجمة دقيقة موجودة في القاموس
- `fuzzy`: ترجمة تقريبية للكلمات المشابهة
- `partial`: ترجمة جزئية (بعض الكلمات مترجمة)
- `not_found`: لم يتم العثور على ترجمة

### 3. الحصول على تفاصيل كلمة

**GET** `/dictionary/{word}`

الحصول على تفاصيل كاملة لكلمة من القاموس.

**مثال:**
```
GET /dictionary/hello
```

**الاستجابة:**
```json
{
  "success": true,
  "word_details": {
    "id": 1,
    "english_word": "hello",
    "arabic_translation": "مرحبا",
    "pronunciation": "həˈloʊ",
    "part_of_speech": "interjection",
    "examples": "[\"Hello, how are you?\", \"Say hello to your friend\"]",
    "frequency_score": 5,
    "created_at": "2025-09-13T22:07:42.988901",
    "updated_at": "2025-09-13T22:07:46.880844"
  }
}
```

### 4. إضافة كلمة جديدة

**POST** `/dictionary`

إضافة كلمة جديدة إلى القاموس.

**طلب البيانات:**
```json
{
  "english_word": "example",
  "arabic_translation": "مثال",
  "pronunciation": "ɪɡˈzæmpəl",
  "part_of_speech": "noun",
  "examples": ["This is an example", "Give me an example"]
}
```

**المعاملات:**
- `english_word` (مطلوب): الكلمة الإنجليزية
- `arabic_translation` (مطلوب): الترجمة العربية
- `pronunciation` (اختياري): النطق الصوتي
- `part_of_speech` (اختياري): نوع الكلمة (اسم، فعل، صفة، إلخ)
- `examples` (اختياري): أمثلة على الاستخدام

**الاستجابة:**
```json
{
  "success": true,
  "message": "تم إضافة الكلمة بنجاح",
  "word_details": {
    "id": 25,
    "english_word": "example",
    "arabic_translation": "مثال",
    "pronunciation": "ɪɡˈzæmpəl",
    "part_of_speech": "noun",
    "examples": "[\"This is an example\", \"Give me an example\"]",
    "frequency_score": 0,
    "created_at": "2025-09-13T22:15:30.123456",
    "updated_at": "2025-09-13T22:15:30.123456"
  }
}
```

### 5. البحث بالبادئة

**GET** `/search/prefix/{prefix}`

البحث عن الكلمات التي تبدأ بالبادئة المحددة.

**معاملات الاستعلام:**
- `limit` (اختياري): عدد النتائج المطلوبة (افتراضي: 10، الحد الأقصى: 50)

**مثال:**
```
GET /search/prefix/comp?limit=5
```

**الاستجابة:**
```json
{
  "success": true,
  "prefix": "comp",
  "results": [
    {
      "id": 3,
      "english_word": "computer",
      "arabic_translation": "حاسوب",
      "pronunciation": "kəmˈpjuːtər",
      "part_of_speech": "noun",
      "examples": "[\"I use my computer daily\", \"The computer is fast\"]",
      "frequency_score": 0,
      "created_at": "2025-09-13T22:07:42.990871",
      "updated_at": "2025-09-13T22:07:42.990873"
    }
  ],
  "count": 1
}
```

### 6. البحث التقريبي

**POST** `/search/fuzzy`

البحث التقريبي عن الكلمات المشابهة.

**طلب البيانات:**
```json
{
  "word": "helo",
  "threshold": 0.6,
  "limit": 5
}
```

**المعاملات:**
- `word` (مطلوب): الكلمة المراد البحث عنها
- `threshold` (اختياري): عتبة التشابه (0.1-1.0، افتراضي: 0.6)
- `limit` (اختياري): عدد النتائج المطلوبة (1-20، افتراضي: 5)

**الاستجابة:**
```json
{
  "success": true,
  "search_word": "helo",
  "threshold": 0.6,
  "results": [
    {
      "id": 1,
      "english_word": "hello",
      "arabic_translation": "مرحبا",
      "pronunciation": "həˈloʊ",
      "part_of_speech": "interjection",
      "examples": "[\"Hello, how are you?\", \"Say hello to your friend\"]",
      "frequency_score": 1,
      "created_at": "2025-09-13T22:07:42.988901",
      "updated_at": "2025-09-13T22:07:46.880844"
    }
  ],
  "count": 1
}
```

### 7. الكلمات الأكثر شيوعاً

**GET** `/popular`

الحصول على الكلمات الأكثر شيوعاً في النظام.

**معاملات الاستعلام:**
- `limit` (اختياري): عدد النتائج المطلوبة (1-100، افتراضي: 50)

**مثال:**
```
GET /popular?limit=10
```

**الاستجابة:**
```json
{
  "success": true,
  "popular_words": [
    {
      "id": 1,
      "english_word": "hello",
      "arabic_translation": "مرحبا",
      "frequency_score": 15,
      "created_at": "2025-09-13T22:07:42.988901",
      "updated_at": "2025-09-13T22:07:46.880844"
    }
  ],
  "count": 1
}
```

### 8. إحصائيات النظام

**GET** `/statistics`

الحصول على إحصائيات شاملة عن أداء النظام.

**الاستجابة:**
```json
{
  "success": true,
  "statistics": {
    "database_statistics": {
      "total_searches": 25,
      "successful_searches": 20,
      "success_rate": 80.0,
      "average_response_time_ms": 2.5,
      "search_types": {
        "exact": 15,
        "fuzzy": 8,
        "prefix": 2
      }
    },
    "cache_statistics": {
      "translation_cache": {
        "size": 150,
        "max_size": 5000,
        "hit_count": 45,
        "miss_count": 20,
        "hit_rate_percentage": 69.23,
        "ttl_seconds": 3600
      },
      "fuzzy_cache": {
        "size": 25,
        "max_size": 2000,
        "hit_count": 8,
        "miss_count": 12,
        "hit_rate_percentage": 40.0,
        "ttl_seconds": 1800
      },
      "prefix_cache": {
        "size": 10,
        "max_size": 1000,
        "hit_count": 5,
        "miss_count": 3,
        "hit_rate_percentage": 62.5,
        "ttl_seconds": 1800
      }
    },
    "engine_settings": {
      "fuzzy_threshold": 0.7,
      "max_suggestions": 5
    }
  }
}
```

### 9. استيراد بيانات القاموس

**POST** `/import`

استيراد بيانات القاموس من ملف JSON أو CSV.

**طلب البيانات:**
- نوع المحتوى: `multipart/form-data`
- الحقل: `file` (ملف JSON أو CSV)

**تنسيق ملف JSON:**
```json
[
  {
    "english_word": "example",
    "arabic_translation": "مثال",
    "pronunciation": "ɪɡˈzæmpəl",
    "part_of_speech": "noun",
    "examples": ["This is an example"]
  }
]
```

**تنسيق ملف CSV:**
```csv
english_word,arabic_translation,pronunciation,part_of_speech,examples
example,مثال,ɪɡˈzæmpəl,noun,"This is an example;Give me an example"
```

**الاستجابة:**
```json
{
  "success": true,
  "message": "تم استيراد 100 إدخال بنجاح",
  "imported_count": 100
}
```

### 10. التحقق من ملف الاستيراد

**POST** `/validate-import`

التحقق من صحة ملف الاستيراد قبل المعالجة.

**طلب البيانات:**
- نوع المحتوى: `multipart/form-data`
- الحقل: `file` (ملف JSON أو CSV)

**الاستجابة:**
```json
{
  "success": true,
  "validation_result": {
    "valid": true,
    "total_entries": 100,
    "sample_entry": {
      "english_word": "example",
      "arabic_translation": "مثال",
      "pronunciation": "ɪɡˈzæmpəl",
      "part_of_speech": "noun",
      "examples": ["This is an example"]
    }
  }
}
```

## رموز الحالة HTTP

- `200 OK`: العملية نجحت
- `201 Created`: تم إنشاء مورد جديد بنجاح
- `400 Bad Request`: خطأ في البيانات المرسلة
- `404 Not Found`: المورد غير موجود
- `500 Internal Server Error`: خطأ في الخادم

## معالجة الأخطاء

جميع الاستجابات تحتوي على حقل `success` يشير إلى نجاح أو فشل العملية. في حالة الفشل، يتم إرجاع تفاصيل الخطأ:

```json
{
  "success": false,
  "error": "وصف الخطأ"
}
```

## أمثلة على الاستخدام

### مثال 1: ترجمة كلمة واحدة

```bash
curl -X POST http://localhost:5000/api/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "hello"}'
```

### مثال 2: البحث التقريبي

```bash
curl -X POST http://localhost:5000/api/search/fuzzy \
  -H "Content-Type: application/json" \
  -d '{"word": "helo", "threshold": 0.6}'
```

### مثال 3: إضافة كلمة جديدة

```bash
curl -X POST http://localhost:5000/api/dictionary \
  -H "Content-Type: application/json" \
  -d '{
    "english_word": "example",
    "arabic_translation": "مثال",
    "pronunciation": "ɪɡˈzæmpəl",
    "part_of_speech": "noun",
    "examples": ["This is an example"]
  }'
```

## ملاحظات الأداء

- النظام يستخدم تقنيات التخزين المؤقت المتقدمة لتحسين الأداء
- متوسط زمن الاستجابة للترجمة الدقيقة: أقل من 5 مللي ثانية
- متوسط زمن الاستجابة للبحث التقريبي: أقل من 50 مللي ثانية
- النظام يدعم معالجة آلاف الطلبات في الثانية

## الحدود والقيود

- الحد الأقصى لطول النص المراد ترجمته: 1000 حرف
- الحد الأقصى لعدد النتائج في البحث: 50
- الحد الأقصى لحجم ملف الاستيراد: 100 ميجابايت
- معدل الطلبات: غير محدود حالياً (يمكن إضافة تحديد المعدل لاحقاً)

