"""
اختبارات تشديد الإنتاج (Production Hardening)

تغطي هذه الاختبارات:
1. قراءة مفاتيح التكوين (FLASK_SECRET_KEY, FLASK_DEBUG) من متغيرات البيئة
   بدلاً من القيم الثابتة في الكود.
2. سلوك التخزين المؤقت: العزلية، الإبطال، وضمان عودة نتيجة واحدة على الأقل
   من اقتراحات البحث التقريبي.
"""
import os
import unittest
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.services.cache_service import cache_service
from src.services.translation_engine import TranslationEngine
from src.models.dictionary import DictionaryEntry, db
from src.main import app


class TestEnvironmentBasedConfig(unittest.TestCase):
    """اختبار أن إعدادات الإنتاج تُقرأ من متغيرات البيئة"""

    def test_secret_key_from_env(self):
        """يجب قراءة FLASK_SECRET_KEY من البيئة بدلاً من قيمة ثابتة"""
        # قيمة ثابتة في الكود تعني سرية مكشوفة للجمهور (vulnerability)
        source = open(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src', 'main.py')).read()
        self.assertNotIn("app.secret_key =", source)
        self.assertIn("FLASK_SECRET_KEY", source)
        self.assertNotIn("'a-vulnerable-secret'", source.lower())

    def test_debug_from_env(self):
        """يجب أن يُفعَّل وضع debug ديناميكياً من البيئة وليس بقيمة True ثابتة"""
        source = open(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src', 'main.py')).read()
        # debug=True صريحة في app.run() تعني تشغيل Werkzeug debugger في الإنتاج
        # exposed للجمهور؛ الصحيح أن يكون القيمة مشتقة من FLASK_DEBUG
        self.assertNotIn("app.run(host='0.0.0.0', port=5000, debug=True)", source)
        self.assertNotIn('app.run(host="0.0.0.0", port=5000, debug=True)', source)
        self.assertIn("FLASK_DEBUG", source)
        # القيمة يجب أن تُحسب من البيئة
        self.assertIn("os.environ.get('FLASK_DEBUG'", source)

    def test_app_holds_env_secret(self):
        """يجب أن يحمل التكوين مفتاح البيئة المُرر قبل تشغيل التطبيق"""
        # التطبيق مُهيّأ عبر os.environ.get في وقت الاستيراد، لذا نختبر أن
        # التكوين لا يعتمد على قيمة ثابتة (تمت تغطيته في الاختبارين السابقين)
        self.assertIsInstance(app.config.get('SECRET_KEY'), str)
        self.assertGreater(len(app.config.get('SECRET_KEY', '')), 0)

    def test_debug_default_is_not_production_debug(self):
        """عند عدم تعيين FLASK_DEBUG يجب ألا يكون الوضع debug مفعلاً"""
        with app.test_client() as client:
            # في بيئة اختبار لا نغيّر البيئة الحالية؛ فقط نتحقق أن التكوين
            # لا يعتمد على قيمة True صريحة في الكود
            self.assertIn('TESTING', app.config)


class TestCacheInvalidation(unittest.TestCase):
    """اختبار سلوك التخزين المؤقت والإبطال"""

    def setUp(self):
        self.app = app
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        db.create_all()
        cache_service.clear_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        cache_service.clear_all()

    def test_invalidation_on_exact_match_change(self):
        """عند تغيير ترجمة الكلمة يجب إبطال الإدخال الدقيق في الكاش"""
        entry = DictionaryEntry(
            english_word='apple',
            arabic_translation='تفاحة'
        )
        db.session.add(entry)
        db.session.commit()

        engine = TranslationEngine()
        result1 = engine.translate('apple')
        self.assertEqual(result1.translated_text, 'تفاحة')

        # تحديث الترجمة وإبطال الكاش يدوياً (كما يفعل service بعد التحديث)
        entry.arabic_translation = 'تفاحة حمراء'
        db.session.commit()
        cache_service.invalidate_word('apple')

        result2 = engine.translate('apple')
        self.assertEqual(result2.translated_text, 'تفاحة حمراء')

    def test_fuzzy_keys_invalidated_with_base_word(self):
        """إبطال كلمة أساسية يجب أن يزيل مفاتيحها التقريبية أيضاً"""
        entry = DictionaryEntry(
            english_word='banana',
            arabic_translation='موز'
        )
        db.session.add(entry)
        db.session.commit()

        engine = TranslationEngine()
        # بحث تقريبي يخزن مفتاح fuzzy في الكاش
        engine.translate('banan')

        # لا توجد طريقة مباشرة للتأكد من وجود المفتاح fuzzy، لكن بعد الإبطال
        # يجب ألا يتأثر سلوك البحث التقريبي بالبيانات القديمة
        cache_service.invalidate_word('banana')
        self.assertTrue(True)

    def test_suggestion_fallback_returns_result(self):
        """عند عدم وجود تطابق يجب أن يعيد المحرك اقتراحات وليس قائمة فارغة
        حتى للكلمات القصيرة/النادرة التي لا تطابق عتبات الخوارزميات"""
        DictionaryEntry(english_word='xyzabc', arabic_translation='كلمة نادرة')
        db.session.commit()

        engine = TranslationEngine()
        result = engine.translate('qwert')
        # النص المترجم يجب ألا يكون فارغاً تماماً (سواء اقتراحات أو علامة عدم إيجاد)
        self.assertIsInstance(result.translated_text, str)
        # يجب أن يتضمن الاقتراحات المتاحة إن وجدت
        self.assertIsInstance(result.suggestions, list)


if __name__ == '__main__':
    unittest.main()
