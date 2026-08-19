import json
import time
from typing import Optional, Dict, Any, List
from functools import wraps

class InMemoryCache:
    """
    نظام تخزين مؤقت في الذاكرة بسيط وفعال
    يمكن استبداله بـ Redis في بيئة الإنتاج
    """
    
    def __init__(self, max_size: int = 10000, ttl_seconds: int = 3600):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.access_times: Dict[str, float] = {}
        self.hit_count = 0
        self.miss_count = 0
    
    def get(self, key: str) -> Optional[Any]:
        """
        الحصول على قيمة من التخزين المؤقت
        """
        if key not in self.cache:
            self.miss_count += 1
            return None
        
        # التحقق من انتهاء صلاحية البيانات
        cache_entry = self.cache[key]
        if time.time() - cache_entry['timestamp'] > self.ttl_seconds:
            self._remove(key)
            self.miss_count += 1
            return None
        
        # تحديث وقت الوصول للـ LRU
        self.access_times[key] = time.time()
        self.hit_count += 1
        return cache_entry['value']
    
    def set(self, key: str, value: Any) -> None:
        """
        تخزين قيمة في التخزين المؤقت
        """
        # إزالة الإدخالات القديمة إذا تم الوصول للحد الأقصى
        if len(self.cache) >= self.max_size and key not in self.cache:
            self._evict_lru()
        
        self.cache[key] = {
            'value': value,
            'timestamp': time.time()
        }
        self.access_times[key] = time.time()
    
    def delete(self, key: str) -> bool:
        """
        حذف إدخال من التخزين المؤقت
        """
        if key in self.cache:
            self._remove(key)
            return True
        return False
    
    def clear(self) -> None:
        """
        مسح جميع البيانات من التخزين المؤقت
        """
        self.cache.clear()
        self.access_times.clear()
        self.hit_count = 0
        self.miss_count = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """
        الحصول على إحصائيات التخزين المؤقت
        """
        total_requests = self.hit_count + self.miss_count
        hit_rate = (self.hit_count / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
            'hit_count': self.hit_count,
            'miss_count': self.miss_count,
            'hit_rate_percentage': round(hit_rate, 2),
            'ttl_seconds': self.ttl_seconds
        }
    
    def _remove(self, key: str) -> None:
        """
        إزالة إدخال من التخزين المؤقت
        """
        if key in self.cache:
            del self.cache[key]
        if key in self.access_times:
            del self.access_times[key]
    
    def _evict_lru(self) -> None:
        """
        إزالة الإدخال الأقل استخداماً (LRU)
        """
        if not self.access_times:
            return
        
        # العثور على المفتاح الأقل استخداماً
        lru_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
        self._remove(lru_key)

class CacheService:
    """
    خدمة التخزين المؤقت الرئيسية للنظام
    """
    
    def __init__(self):
        # تخزين مؤقت للترجمات الدقيقة
        self.translation_cache = InMemoryCache(max_size=5000, ttl_seconds=3600)
        
        # تخزين مؤقت للبحث التقريبي
        self.fuzzy_cache = InMemoryCache(max_size=2000, ttl_seconds=1800)
        
        # تخزين مؤقت للبحث بالبادئة
        self.prefix_cache = InMemoryCache(max_size=1000, ttl_seconds=1800)
    
    def get_translation(self, word: str) -> Optional[Dict[str, Any]]:
        """
        الحصول على ترجمة من التخزين المؤقت
        """
        cache_key = f"exact:{word.lower()}"
        return self.translation_cache.get(cache_key)
    
    def set_translation(self, word: str, translation_data: Dict[str, Any]) -> None:
        """
        تخزين ترجمة في التخزين المؤقت
        """
        cache_key = f"exact:{word.lower()}"
        self.translation_cache.set(cache_key, translation_data)
    
    def get_fuzzy_results(self, word: str, threshold: float) -> Optional[List[Dict[str, Any]]]:
        """
        الحصول على نتائج البحث التقريبي من التخزين المؤقت
        """
        cache_key = f"fuzzy:{word.lower()}:{threshold}"
        return self.fuzzy_cache.get(cache_key)
    
    def set_fuzzy_results(self, word: str, threshold: float, results: List[Dict[str, Any]]) -> None:
        """
        تخزين نتائج البحث التقريبي في التخزين المؤقت
        """
        cache_key = f"fuzzy:{word.lower()}:{threshold}"
        self.fuzzy_cache.set(cache_key, results)
    
    def get_prefix_results(self, prefix: str) -> Optional[List[Dict[str, Any]]]:
        """
        الحصول على نتائج البحث بالبادئة من التخزين المؤقت
        """
        cache_key = f"prefix:{prefix.lower()}"
        return self.prefix_cache.get(cache_key)
    
    def set_prefix_results(self, prefix: str, results: List[Dict[str, Any]]) -> None:
        """
        تخزين نتائج البحث بالبادئة في التخزين المؤقت
        """
        cache_key = f"prefix:{prefix.lower()}"
        self.prefix_cache.set(cache_key, results)
    
    def invalidate_word(self, word: str) -> None:
        """
        إلغاء صحة التخزين المؤقت لكلمة معينة (دقيقة وتقريبية وبواسطة البادئة)
        """
        # إزالة الترجمة الدقيقة
        exact_key = f"exact:{word.lower()}"
        self.translation_cache.delete(exact_key)

        # إزالة نتائج البحث التقريبي المتعلقة بالكلمة
        # (هذا مبسط - في التطبيق الحقيقي قد نحتاج لمنطق أكثر تعقيداً)
        keys_to_remove = [
            k for k in self.fuzzy_cache.cache
            if f"fuzzy:{word.lower()}:" in k
        ]
        for k in keys_to_remove:
            self.fuzzy_cache.delete(k)

    def get_all_stats(self) -> Dict[str, Any]:
        """
        الحصول على إحصائيات جميع أنواع التخزين المؤقت
        """
        return {
            'translation_cache': self.translation_cache.get_stats(),
            'fuzzy_cache': self.fuzzy_cache.get_stats(),
            'prefix_cache': self.prefix_cache.get_stats()
        }
    
    def clear_all(self) -> None:
        """
        مسح جميع أنواع التخزين المؤقت
        """
        self.translation_cache.clear()
        self.fuzzy_cache.clear()
        self.prefix_cache.clear()

# إنشاء مثيل عام لخدمة التخزين المؤقت
cache_service = CacheService()

def cached_translation(func):
    """
    ديكوريتر للتخزين المؤقت للترجمات
    """
    @wraps(func)
    def wrapper(word: str, *args, **kwargs):
        # محاولة الحصول على النتيجة من التخزين المؤقت
        cached_result = cache_service.get_translation(word)
        if cached_result is not None:
            return cached_result
        
        # تنفيذ الدالة الأصلية إذا لم توجد في التخزين المؤقت
        result = func(word, *args, **kwargs)
        
        # تخزين النتيجة في التخزين المؤقت إذا كانت موجودة
        if result is not None:
            cache_service.set_translation(word, result)
        
        return result
    
    return wrapper

