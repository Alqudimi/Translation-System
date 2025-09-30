import json
import time
from typing import List, Optional, Dict, Any
from difflib import SequenceMatcher
from src.models.dictionary import DictionaryEntry, SearchLog, db
from sqlalchemy import or_, func

class DictionaryService:
    """
    خدمة القاموس المسؤولة عن جميع العمليات المتعلقة بالبحث والترجمة
    """
    
    @staticmethod
    def add_entry(english_word: str, arabic_translation: str, 
                  pronunciation: str = None, part_of_speech: str = None, 
                  examples: List[str] = None) -> DictionaryEntry:
        """
        إضافة إدخال جديد إلى القاموس
        """
        # التحقق من وجود الكلمة مسبقاً
        existing_entry = DictionaryEntry.query.filter_by(english_word=english_word.lower()).first()
        if existing_entry:
            raise ValueError(f"الكلمة '{english_word}' موجودة بالفعل في القاموس")
        
        # تحويل الأمثلة إلى JSON string إذا كانت موجودة
        examples_json = json.dumps(examples, ensure_ascii=False) if examples else None
        
        entry = DictionaryEntry(
            english_word=english_word.lower(),
            arabic_translation=arabic_translation,
            pronunciation=pronunciation,
            part_of_speech=part_of_speech,
            examples=examples_json
        )
        
        db.session.add(entry)
        db.session.commit()
        return entry
    
    @staticmethod
    def get_exact_translation(word: str) -> Optional[DictionaryEntry]:
        """
        البحث عن ترجمة دقيقة للكلمة
        """
        start_time = time.time()
        
        entry = DictionaryEntry.query.filter_by(english_word=word.lower()).first()
        
        # تسجيل عملية البحث
        response_time = (time.time() - start_time) * 1000
        DictionaryService._log_search(word, 'exact', entry is not None, response_time)
        
        # تحديث نقاط الشيوع إذا تم العثور على الكلمة
        if entry:
            entry.frequency_score += 1
            db.session.commit()
        
        return entry
    
    @staticmethod
    def search_fuzzy(word: str, threshold: float = 0.6, limit: int = 5) -> List[DictionaryEntry]:
        """
        البحث التقريبي عن الكلمات المشابهة
        """
        start_time = time.time()
        
        # الحصول على جميع الكلمات الإنجليزية
        all_words = db.session.query(DictionaryEntry.english_word).all()
        
        # حساب التشابه مع كل كلمة
        similar_words = []
        for (db_word,) in all_words:
            similarity = SequenceMatcher(None, word.lower(), db_word).ratio()
            if similarity >= threshold:
                similar_words.append((db_word, similarity))
        
        # ترتيب النتائج حسب التشابه
        similar_words.sort(key=lambda x: x[1], reverse=True)
        
        # الحصول على الإدخالات المطابقة
        results = []
        for db_word, _ in similar_words[:limit]:
            entry = DictionaryEntry.query.filter_by(english_word=db_word).first()
            if entry:
                results.append(entry)
        
        # تسجيل عملية البحث
        response_time = (time.time() - start_time) * 1000
        DictionaryService._log_search(word, 'fuzzy', len(results) > 0, response_time)
        
        return results
    
    @staticmethod
    def search_prefix(prefix: str, limit: int = 10) -> List[DictionaryEntry]:
        """
        البحث عن الكلمات التي تبدأ بالبادئة المحددة
        """
        start_time = time.time()
        
        results = DictionaryEntry.query.filter(
            DictionaryEntry.english_word.like(f"{prefix.lower()}%")
        ).limit(limit).all()
        
        # تسجيل عملية البحث
        response_time = (time.time() - start_time) * 1000
        DictionaryService._log_search(prefix, 'prefix', len(results) > 0, response_time)
        
        return results
    
    @staticmethod
    def search_arabic_to_english(arabic_word: str) -> List[DictionaryEntry]:
        """
        البحث العكسي من العربية إلى الإنجليزية
        """
        start_time = time.time()
        
        results = DictionaryEntry.query.filter(
            DictionaryEntry.arabic_translation.contains(arabic_word)
        ).all()
        
        # تسجيل عملية البحث
        response_time = (time.time() - start_time) * 1000
        DictionaryService._log_search(arabic_word, 'arabic_to_english', len(results) > 0, response_time)
        
        return results
    
    @staticmethod
    def get_popular_words(limit: int = 100) -> List[DictionaryEntry]:
        """
        الحصول على الكلمات الأكثر شيوعاً للتخزين المؤقت
        """
        return DictionaryEntry.query.order_by(
            DictionaryEntry.frequency_score.desc()
        ).limit(limit).all()
    
    @staticmethod
    def bulk_import(entries: List[Dict[str, Any]]) -> int:
        """
        استيراد مجموعة كبيرة من الإدخالات بكفاءة
        """
        imported_count = 0
        
        for entry_data in entries:
            try:
                # التحقق من وجود الحقول المطلوبة
                if 'english_word' not in entry_data or 'arabic_translation' not in entry_data:
                    continue
                
                # التحقق من عدم وجود الكلمة مسبقاً
                existing = DictionaryEntry.query.filter_by(
                    english_word=entry_data['english_word'].lower()
                ).first()
                
                if existing:
                    continue
                
                # تحويل الأمثلة إلى JSON إذا كانت موجودة
                examples_json = None
                if 'examples' in entry_data and entry_data['examples']:
                    examples_json = json.dumps(entry_data['examples'], ensure_ascii=False)
                
                entry = DictionaryEntry(
                    english_word=entry_data['english_word'].lower(),
                    arabic_translation=entry_data['arabic_translation'],
                    pronunciation=entry_data.get('pronunciation'),
                    part_of_speech=entry_data.get('part_of_speech'),
                    examples=examples_json
                )
                
                db.session.add(entry)
                imported_count += 1
                
                # حفظ كل 1000 إدخال لتجنب مشاكل الذاكرة
                if imported_count % 1000 == 0:
                    db.session.commit()
                    
            except Exception as e:
                print(f"خطأ في استيراد الإدخال: {entry_data}, الخطأ: {str(e)}")
                continue
        
        # حفظ الإدخالات المتبقية
        db.session.commit()
        return imported_count
    
    @staticmethod
    def _log_search(search_term: str, search_type: str, found: bool, response_time: float):
        """
        تسجيل عملية البحث لتحليل الأداء
        """
        log_entry = SearchLog(
            search_term=search_term,
            search_type=search_type,
            found=found,
            response_time_ms=response_time
        )
        db.session.add(log_entry)
        db.session.commit()
    
    @staticmethod
    def get_search_statistics() -> Dict[str, Any]:
        """
        الحصول على إحصائيات البحث لمراقبة الأداء
        """
        total_searches = SearchLog.query.count()
        successful_searches = SearchLog.query.filter_by(found=True).count()
        
        avg_response_time = db.session.query(
            func.avg(SearchLog.response_time_ms)
        ).scalar() or 0
        
        search_types = db.session.query(
            SearchLog.search_type,
            func.count(SearchLog.id)
        ).group_by(SearchLog.search_type).all()
        
        return {
            'total_searches': total_searches,
            'successful_searches': successful_searches,
            'success_rate': (successful_searches / total_searches * 100) if total_searches > 0 else 0,
            'average_response_time_ms': round(avg_response_time, 2),
            'search_types': dict(search_types)
        }

