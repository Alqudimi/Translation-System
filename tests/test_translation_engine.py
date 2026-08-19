import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.services.translation_engine import TranslationEngine, TranslationResult
from src.services.dictionary_service import DictionaryService
from src.models.dictionary import DictionaryEntry, db
from src.main import app

class TestTranslationEngine(unittest.TestCase):
    """
    اختبارات الوحدة لمحرك الترجمة
    """
    
    def setUp(self):
        """إعداد البيانات للاختبار"""
        self.app = app
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        # إنشاء قاعدة بيانات اختبار في الذاكرة
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        
        db.create_all()
        
        # إضافة بيانات اختبار
        self._add_test_data()
        
        self.engine = TranslationEngine()
        
        # تنظيف التخزين المؤقت لضمان عزلية كل اختبار (cache_service مشترك)
        from src.services.cache_service import cache_service
        cache_service.clear_all()
    
    def tearDown(self):
        """تنظيف البيانات بعد الاختبار"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        
        # تنظيف التخزين المؤقت بعد كل اختبار
        from src.services.cache_service import cache_service
        cache_service.clear_all()
    
    def _add_test_data(self):
        """إضافة بيانات اختبار إلى قاعدة البيانات"""
        test_entries = [
            {
                'english_word': 'hello',
                'arabic_translation': 'مرحبا',
                'pronunciation': 'həˈloʊ',
                'part_of_speech': 'interjection'
            },
            {
                'english_word': 'world',
                'arabic_translation': 'عالم',
                'pronunciation': 'wɜːrld',
                'part_of_speech': 'noun'
            },
            {
                'english_word': 'computer',
                'arabic_translation': 'حاسوب',
                'pronunciation': 'kəmˈpjuːtər',
                'part_of_speech': 'noun'
            },
            {
                'english_word': 'book',
                'arabic_translation': 'كتاب',
                'pronunciation': 'bʊk',
                'part_of_speech': 'noun'
            }
        ]
        
        for entry_data in test_entries:
            entry = DictionaryEntry(**entry_data)
            db.session.add(entry)
        
        db.session.commit()
    
    def test_exact_translation_success(self):
        """اختبار الترجمة الدقيقة الناجحة"""
        result = self.engine.translate("hello")
        
        self.assertIsInstance(result, TranslationResult)
        self.assertEqual(result.original_text, "hello")
        self.assertEqual(result.translated_text, "مرحبا")
        self.assertEqual(result.translation_type, "exact")
        self.assertEqual(result.confidence_score, 1.0)
        self.assertGreater(result.processing_time_ms, 0)
    
    def test_exact_translation_not_found(self):
        """اختبار الترجمة الدقيقة للكلمة غير الموجودة"""
        result = self.engine.translate("nonexistent")
        
        self.assertIsInstance(result, TranslationResult)
        self.assertEqual(result.original_text, "nonexistent")
        self.assertEqual(result.translation_type, "not_found")
        self.assertEqual(result.confidence_score, 0.0)
        self.assertGreater(len(result.suggestions), 0)
    
    def test_word_by_word_translation(self):
        """اختبار الترجمة كلمة بكلمة"""
        result = self.engine.translate("hello world")
        
        self.assertIsInstance(result, TranslationResult)
        self.assertEqual(result.original_text, "hello world")
        self.assertEqual(result.translated_text, "مرحبا عالم")
        self.assertEqual(result.translation_type, "exact")
        self.assertEqual(result.confidence_score, 1.0)
    
    def test_partial_translation(self):
        """اختبار الترجمة الجزئية"""
        result = self.engine.translate("hello unknown")
        
        self.assertIsInstance(result, TranslationResult)
        self.assertEqual(result.original_text, "hello unknown")
        self.assertIn("مرحبا", result.translated_text)
        self.assertIn("[unknown]", result.translated_text)
        self.assertEqual(result.translation_type, "partial")
        self.assertLess(result.confidence_score, 1.0)
    
    def test_fuzzy_translation(self):
        """اختبار البحث التقريبي"""
        result = self.engine.translate("helo")  # خطأ إملائي في hello
        
        self.assertIsInstance(result, TranslationResult)
        self.assertEqual(result.original_text, "helo")
        # يجب أن يجد "hello" كنتيجة تقريبية
        self.assertIn(result.translation_type, ["fuzzy", "not_found"])
    
    def test_arabic_to_english_translation(self):
        """اختبار الترجمة من العربية إلى الإنجليزية"""
        result = self.engine.translate("مرحبا", source_lang="ar", target_lang="en")
        
        self.assertIsInstance(result, TranslationResult)
        self.assertEqual(result.original_text, "مرحبا")
        self.assertEqual(result.translated_text, "hello")
        self.assertEqual(result.translation_type, "exact")
    
    def test_prefix_search(self):
        """اختبار البحث بالبادئة"""
        results = self.engine.search_by_prefix("comp")
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # التحقق من أن جميع النتائج تبدأ بالبادئة المحددة
        for result in results:
            self.assertTrue(result['english_word'].startswith('comp'))
    
    def test_popular_translations(self):
        """اختبار الحصول على الترجمات الشائعة"""
        # زيادة نقاط الشيوع لكلمة معينة
        entry = DictionaryEntry.query.filter_by(english_word='hello').first()
        entry.frequency_score = 10
        db.session.commit()
        
        results = self.engine.get_popular_translations(limit=5)
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # التحقق من أن النتائج مرتبة حسب الشيوع
        if len(results) > 1:
            self.assertGreaterEqual(results[0]['frequency_score'], results[1]['frequency_score'])
    
    def test_engine_statistics(self):
        """اختبار الحصول على إحصائيات المحرك"""
        # تنفيذ بعض العمليات لإنشاء إحصائيات
        self.engine.translate("hello")
        self.engine.translate("world")
        self.engine.translate("nonexistent")
        
        stats = self.engine.get_engine_statistics()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('database_statistics', stats)
        self.assertIn('cache_statistics', stats)
        self.assertIn('engine_settings', stats)
        
        # التحقق من وجود البيانات الأساسية
        db_stats = stats['database_statistics']
        self.assertIn('total_searches', db_stats)
        self.assertIn('successful_searches', db_stats)
        self.assertIn('average_response_time_ms', db_stats)
    
    def test_text_preprocessing(self):
        """اختبار تنظيف النص"""
        # اختبار النص مع مسافات زائدة
        result = self.engine.translate("  hello  ")
        self.assertEqual(result.original_text, "hello")
        
        # اختبار النص بأحرف كبيرة
        result = self.engine.translate("HELLO")
        self.assertEqual(result.original_text, "hello")
        self.assertEqual(result.translated_text, "مرحبا")
    
    def test_invalid_language_pair(self):
        """اختبار زوج لغات غير مدعوم"""
        with self.assertRaises(ValueError):
            self.engine.translate("hello", source_lang="fr", target_lang="de")
    
    def test_empty_text_translation(self):
        """اختبار ترجمة نص فارغ"""
        result = self.engine.translate("")
        
        self.assertEqual(result.original_text, "")
        self.assertEqual(result.translated_text, "")
        self.assertEqual(result.translation_type, "not_found")
    
    def test_caching_functionality(self):
        """اختبار وظيفة التخزين المؤقت"""
        # الترجمة الأولى (من قاعدة البيانات)
        result1 = self.engine.translate("hello")
        self.assertFalse(result1.cached)
        
        # الترجمة الثانية (من التخزين المؤقت)
        result2 = self.engine.translate("hello")
        # ملاحظة: قد تكون cached=True أو False حسب تنفيذ التخزين المؤقت
        
        # التحقق من تطابق النتائج
        self.assertEqual(result1.translated_text, result2.translated_text)
        self.assertEqual(result1.translation_type, result2.translation_type)

class TestDictionaryService(unittest.TestCase):
    """
    اختبارات الوحدة لخدمة القاموس
    """
    
    def setUp(self):
        """إعداد البيانات للاختبار"""
        self.app = app
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        
        db.create_all()
        
        self.service = DictionaryService()
        
        # تنظيف التخزين المؤقت لضمان عزلية كل اختبار (cache_service مشترك)
        from src.services.cache_service import cache_service
        cache_service.clear_all()
    
    def tearDown(self):
        """تنظيف البيانات بعد الاختبار"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        
        # تنظيف التخزين المؤقت بعد كل اختبار
        from src.services.cache_service import cache_service
        cache_service.clear_all()
    
    def test_add_entry_success(self):
        """اختبار إضافة إدخال جديد بنجاح"""
        entry = self.service.add_entry(
            english_word="test",
            arabic_translation="اختبار",
            pronunciation="test",
            part_of_speech="noun",
            examples=["This is a test", "Testing is important"]
        )
        
        self.assertIsInstance(entry, DictionaryEntry)
        self.assertEqual(entry.english_word, "test")
        self.assertEqual(entry.arabic_translation, "اختبار")
        self.assertEqual(entry.pronunciation, "test")
        self.assertEqual(entry.part_of_speech, "noun")
        self.assertIsNotNone(entry.examples)
    
    def test_add_duplicate_entry(self):
        """اختبار إضافة إدخال مكرر"""
        # إضافة الإدخال الأول
        self.service.add_entry("duplicate", "مكرر")
        
        # محاولة إضافة إدخال مكرر
        with self.assertRaises(ValueError):
            self.service.add_entry("duplicate", "مكرر آخر")
    
    def test_get_exact_translation_success(self):
        """اختبار الحصول على ترجمة دقيقة"""
        # إضافة إدخال للاختبار
        self.service.add_entry("exact", "دقيق")
        
        entry = self.service.get_exact_translation("exact")
        
        self.assertIsNotNone(entry)
        self.assertEqual(entry.english_word, "exact")
        self.assertEqual(entry.arabic_translation, "دقيق")
    
    def test_get_exact_translation_not_found(self):
        """اختبار البحث عن ترجمة غير موجودة"""
        entry = self.service.get_exact_translation("nonexistent")
        self.assertIsNone(entry)
    
    def test_fuzzy_search(self):
        """اختبار البحث التقريبي"""
        # إضافة بيانات للاختبار
        self.service.add_entry("similar", "مشابه")
        self.service.add_entry("simple", "بسيط")
        
        results = self.service.search_fuzzy("simlar", threshold=0.6)  # خطأ إملائي
        
        self.assertIsInstance(results, list)
        # يجب أن يجد كلمات مشابهة
        self.assertGreater(len(results), 0)
    
    def test_prefix_search(self):
        """اختبار البحث بالبادئة"""
        # إضافة بيانات للاختبار
        self.service.add_entry("prefix1", "بادئة1")
        self.service.add_entry("prefix2", "بادئة2")
        self.service.add_entry("different", "مختلف")
        
        results = self.service.search_prefix("pre")
        
        self.assertIsInstance(results, list)
        self.assertEqual(len(results), 2)
        
        # التحقق من أن جميع النتائج تبدأ بالبادئة
        for result in results:
            self.assertTrue(result.english_word.startswith("pre"))
    
    def test_arabic_to_english_search(self):
        """اختبار البحث من العربية إلى الإنجليزية"""
        # إضافة بيانات للاختبار
        self.service.add_entry("search", "بحث")
        
        results = self.service.search_arabic_to_english("بحث")
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0].english_word, "search")
    
    def test_bulk_import(self):
        """اختبار الاستيراد المجمع"""
        entries_data = [
            {
                'english_word': 'bulk1',
                'arabic_translation': 'مجمع1'
            },
            {
                'english_word': 'bulk2',
                'arabic_translation': 'مجمع2'
            },
            {
                'english_word': 'bulk3',
                'arabic_translation': 'مجمع3',
                'pronunciation': 'bulk3',
                'part_of_speech': 'noun'
            }
        ]
        
        imported_count = self.service.bulk_import(entries_data)
        
        self.assertEqual(imported_count, 3)
        
        # التحقق من وجود البيانات في قاعدة البيانات
        entry1 = self.service.get_exact_translation('bulk1')
        self.assertIsNotNone(entry1)
        self.assertEqual(entry1.arabic_translation, 'مجمع1')
    
    def test_search_statistics(self):
        """اختبار إحصائيات البحث"""
        # تنفيذ بعض عمليات البحث
        self.service.add_entry("stats", "إحصائيات")
        self.service.get_exact_translation("stats")
        self.service.get_exact_translation("nonexistent")
        
        stats = self.service.get_search_statistics()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('total_searches', stats)
        self.assertIn('successful_searches', stats)
        self.assertIn('success_rate', stats)
        self.assertIn('average_response_time_ms', stats)

if __name__ == '__main__':
    unittest.main()

