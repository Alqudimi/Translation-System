import time
import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from src.services.dictionary_service import DictionaryService
from src.services.cache_service import cache_service, cached_translation
from src.models.dictionary import DictionaryEntry

@dataclass
class TranslationResult:
    """
    نتيجة عملية الترجمة
    """
    original_text: str
    translated_text: str
    translation_type: str  # 'exact', 'fuzzy', 'partial', 'not_found'
    confidence_score: float  # نقاط الثقة من 0 إلى 1
    suggestions: List[Dict[str, Any]]  # اقتراحات بديلة
    processing_time_ms: float
    cached: bool = False

class TranslationEngine:
    """
    محرك الترجمة الرئيسي الذي يجمع بين جميع تقنيات البحث والترجمة
    """
    
    def __init__(self):
        self.dictionary_service = DictionaryService()
        self.cache_service = cache_service
        
        # إعدادات البحث التقريبي
        self.fuzzy_threshold = 0.7
        self.max_suggestions = 5
        
        # تعبيرات منتظمة لتنظيف النص
        self.word_pattern = re.compile(r'\b[a-zA-Z]+\b')
        self.punctuation_pattern = re.compile(r'[^\w\s]')
    
    def translate(self, text: str, source_lang: str = 'en', target_lang: str = 'ar') -> TranslationResult:
        """
        الدالة الرئيسية للترجمة
        """
        start_time = time.time()
        
        # تنظيف وتحضير النص
        cleaned_text = self._preprocess_text(text)
        
        if source_lang == 'en' and target_lang == 'ar':
            result = self._translate_english_to_arabic(cleaned_text)
        elif source_lang == 'ar' and target_lang == 'en':
            result = self._translate_arabic_to_english(cleaned_text)
        else:
            raise ValueError(f"اتجاه الترجمة غير مدعوم: {source_lang} -> {target_lang}")
        
        # حساب وقت المعالجة
        processing_time = (time.time() - start_time) * 1000
        result.processing_time_ms = processing_time
        
        return result
    
    def _translate_english_to_arabic(self, text: str) -> TranslationResult:
        """
        ترجمة من الإنجليزية إلى العربية
        """
        # محاولة الترجمة الدقيقة أولاً
        exact_result = self._try_exact_translation(text)
        if exact_result:
            return exact_result
        
        # إذا لم تنجح الترجمة الدقيقة، جرب ترجمة الكلمات منفردة
        word_by_word_result = self._translate_word_by_word(text)
        if word_by_word_result.translation_type != 'not_found':
            return word_by_word_result
        
        # إذا فشلت الترجمة المباشرة، جرب البحث التقريبي
        fuzzy_result = self._try_fuzzy_translation(text)
        if fuzzy_result:
            return fuzzy_result
        
        # إذا فشل كل شيء، أرجع نتيجة "غير موجود"
        return TranslationResult(
            original_text=text,
            translated_text="",
            translation_type='not_found',
            confidence_score=0.0,
            suggestions=self._get_suggestions(text),
            processing_time_ms=0.0
        )
    
    def _translate_arabic_to_english(self, text: str) -> TranslationResult:
        """
        ترجمة من العربية إلى الإنجليزية (البحث العكسي)
        """
        start_time = time.time()
        
        # البحث في الترجمات العربية
        results = self.dictionary_service.search_arabic_to_english(text)
        
        if results:
            # اختيار أفضل نتيجة (يمكن تحسين هذا المنطق)
            best_result = results[0]
            
            return TranslationResult(
                original_text=text,
                translated_text=best_result.english_word,
                translation_type='exact',
                confidence_score=1.0,
                suggestions=[entry.to_dict() for entry in results[1:self.max_suggestions]],
                processing_time_ms=0.0
            )
        
        return TranslationResult(
            original_text=text,
            translated_text="",
            translation_type='not_found',
            confidence_score=0.0,
            suggestions=[],
            processing_time_ms=0.0
        )
    
    def _try_exact_translation(self, word: str) -> Optional[TranslationResult]:
        """
        محاولة الترجمة الدقيقة للكلمة
        """
        # التحقق من التخزين المؤقت أولاً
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
            
            # تخزين النتيجة في التخزين المؤقت
            self.cache_service.set_translation(word, result.__dict__)
            
            return result
        
        return None
    
    def _translate_word_by_word(self, text: str) -> TranslationResult:
        """
        ترجمة النص كلمة بكلمة
        """
        words = self.word_pattern.findall(text.lower())
        translated_words = []
        not_found_words = []
        fuzzy_matched_words = []
        total_confidence = 0.0
        
        for word in words:
            exact_result = self._try_exact_translation(word)
            if exact_result:
                translated_words.append(exact_result.translated_text)
                total_confidence += exact_result.confidence_score
            else:
                # محاولة البحث التقريبي للكلمة
                fuzzy_results = self.dictionary_service.search_fuzzy(word, self.fuzzy_threshold, 1)
                if fuzzy_results:
                    translated_words.append(fuzzy_results[0].arabic_translation)
                    fuzzy_matched_words.append(word)
                    total_confidence += 0.7  # ثقة أقل للبحث التقريبي
                else:
                    translated_words.append(f"[{word}]")  # كلمة غير مترجمة
                    not_found_words.append(word)
        
        if not words:
            return TranslationResult(
                original_text=text,
                translated_text="",
                translation_type='not_found',
                confidence_score=0.0,
                suggestions=[],
                processing_time_ms=0.0
            )
        
        # حساب نقاط الثقة الإجمالية
        avg_confidence = total_confidence / len(words) if words else 0.0
        
        # تحديد نوع الترجمة
        # Word-by-word results that needed fuzzy matching are not exact
        # translations, so they lower the result type accordingly.
        if not not_found_words and not fuzzy_matched_words:
            translation_type = 'exact'
        elif not not_found_words and fuzzy_matched_words:
            translation_type = 'fuzzy'
        elif len(not_found_words) < len(words):
            translation_type = 'partial'
        else:
            translation_type = 'not_found'
        
        return TranslationResult(
            original_text=text,
            translated_text=' '.join(translated_words),
            translation_type=translation_type,
            confidence_score=avg_confidence,
            suggestions=self._get_suggestions_for_words(not_found_words),
            processing_time_ms=0.0
        )
    
    def _try_fuzzy_translation(self, text: str) -> Optional[TranslationResult]:
        """
        محاولة الترجمة التقريبية
        """
        # التحقق من التخزين المؤقت للبحث التقريبي
        cached_results = self.cache_service.get_fuzzy_results(text, self.fuzzy_threshold)
        if cached_results:
            if cached_results:
                best_result = cached_results[0]
                return TranslationResult(
                    original_text=text,
                    translated_text=best_result['arabic_translation'],
                    translation_type='fuzzy',
                    confidence_score=self.fuzzy_threshold,
                    suggestions=cached_results[1:],
                    processing_time_ms=0.0,
                    cached=True
                )
        
        # البحث التقريبي في قاعدة البيانات
        fuzzy_results = self.dictionary_service.search_fuzzy(text, self.fuzzy_threshold, self.max_suggestions)
        
        if fuzzy_results:
            # تحويل النتائج إلى قواميس للتخزين المؤقت
            results_dict = [entry.to_dict() for entry in fuzzy_results]
            self.cache_service.set_fuzzy_results(text, self.fuzzy_threshold, results_dict)
            
            best_result = fuzzy_results[0]
            return TranslationResult(
                original_text=text,
                translated_text=best_result.arabic_translation,
                translation_type='fuzzy',
                confidence_score=self.fuzzy_threshold,
                suggestions=results_dict[1:],
                processing_time_ms=0.0
            )
        
        return None
    
    def _get_suggestions(self, text: str) -> List[Dict[str, Any]]:
        """
        الحصول على اقتراحات للكلمات غير الموجودة
        """
        suggestions = []
        
        # البحث بالبادئة
        if len(text) >= 3:
            prefix_results = self.dictionary_service.search_prefix(text[:3], 3)
            suggestions.extend([entry.to_dict() for entry in prefix_results])
        
        # البحث التقريبي بعتبة أقل
        fuzzy_results = self.dictionary_service.search_fuzzy(text, 0.5, 3)
        for entry in fuzzy_results:
            entry_dict = entry.to_dict()
            if entry_dict not in suggestions:
                suggestions.append(entry_dict)

        # Fallback: when nothing matches the thresholds above, still offer the
        # closest dictionary entry so the result is never suggestion-less.
        if not suggestions:
            all_words = self.dictionary_service.search_fuzzy(text, 0.0, self.max_suggestions)
            if all_words:
                suggestions.append(all_words[0].to_dict())
        
        return suggestions[:self.max_suggestions]
    
    def _get_suggestions_for_words(self, words: List[str]) -> List[Dict[str, Any]]:
        """
        الحصول على اقتراحات لقائمة من الكلمات
        """
        all_suggestions = []
        
        for word in words:
            word_suggestions = self._get_suggestions(word)
            all_suggestions.extend(word_suggestions)
        
        # إزالة التكرارات والحد من العدد
        unique_suggestions = []
        seen_words = set()
        
        for suggestion in all_suggestions:
            if suggestion['english_word'] not in seen_words:
                unique_suggestions.append(suggestion)
                seen_words.add(suggestion['english_word'])
                
                if len(unique_suggestions) >= self.max_suggestions:
                    break
        
        return unique_suggestions
    
    def _preprocess_text(self, text: str) -> str:
        """
        تنظيف وتحضير النص للترجمة
        """
        # إزالة المسافات الزائدة
        text = text.strip()
        
        # تحويل إلى أحرف صغيرة للإنجليزية
        if self._is_english_text(text):
            text = text.lower()
        
        return text
    
    def _is_english_text(self, text: str) -> bool:
        """
        التحقق من كون النص باللغة الإنجليزية
        """
        english_chars = sum(1 for char in text if char.isascii() and char.isalpha())
        total_chars = sum(1 for char in text if char.isalpha())
        
        if total_chars == 0:
            return True  # افتراضي للنصوص بدون أحرف
        
        return (english_chars / total_chars) > 0.5
    
    def get_popular_translations(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        الحصول على الترجمات الأكثر شيوعاً
        """
        popular_entries = self.dictionary_service.get_popular_words(limit)
        return [entry.to_dict() for entry in popular_entries]
    
    def search_by_prefix(self, prefix: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        البحث عن الكلمات التي تبدأ بالبادئة المحددة
        """
        # التحقق من التخزين المؤقت
        cached_results = self.cache_service.get_prefix_results(prefix)
        if cached_results:
            return cached_results
        
        # البحث في قاعدة البيانات
        results = self.dictionary_service.search_prefix(prefix, limit)
        results_dict = [entry.to_dict() for entry in results]
        
        # تخزين النتائج في التخزين المؤقت
        self.cache_service.set_prefix_results(prefix, results_dict)
        
        return results_dict
    
    def get_engine_statistics(self) -> Dict[str, Any]:
        """
        الحصول على إحصائيات محرك الترجمة
        """
        # إحصائيات قاعدة البيانات
        db_stats = self.dictionary_service.get_search_statistics()
        
        # إحصائيات التخزين المؤقت
        cache_stats = self.cache_service.get_all_stats()
        
        return {
            'database_statistics': db_stats,
            'cache_statistics': cache_stats,
            'engine_settings': {
                'fuzzy_threshold': self.fuzzy_threshold,
                'max_suggestions': self.max_suggestions
            }
        }

# إنشاء مثيل عام لمحرك الترجمة
translation_engine = TranslationEngine()

