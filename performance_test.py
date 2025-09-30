#!/usr/bin/env python3
"""
اختبار الأداء لنظام الترجمة
"""

import time
import statistics
import concurrent.futures
import requests
import json
from typing import List, Dict, Any

class PerformanceTest:
    """
    فئة اختبار الأداء لنظام الترجمة
    """
    
    def __init__(self, base_url: str = "http://localhost:5000/api"):
        self.base_url = base_url
        self.test_words = [
            "hello", "world", "computer", "book", "water",
            "house", "car", "phone", "table", "chair",
            "window", "door", "tree", "flower", "sun",
            "moon", "star", "cloud", "rain", "snow"
        ]
        
    def test_single_translation_performance(self, iterations: int = 100) -> Dict[str, Any]:
        """
        اختبار أداء الترجمة المفردة
        """
        print(f"اختبار أداء الترجمة المفردة ({iterations} تكرار)...")
        
        response_times = []
        successful_requests = 0
        
        for i in range(iterations):
            word = self.test_words[i % len(self.test_words)]
            
            start_time = time.time()
            try:
                response = requests.post(
                    f"{self.base_url}/translate",
                    json={"text": word},
                    timeout=5
                )
                
                if response.status_code == 200:
                    successful_requests += 1
                    data = response.json()
                    # إضافة وقت الاستجابة من الخادم إذا كان متاحاً
                    if 'processing_time_ms' in data:
                        response_times.append(data['processing_time_ms'])
                    else:
                        response_times.append((time.time() - start_time) * 1000)
                else:
                    print(f"خطأ في الطلب {i+1}: {response.status_code}")
                    
            except Exception as e:
                print(f"خطأ في الطلب {i+1}: {str(e)}")
        
        if response_times:
            return {
                'test_type': 'single_translation',
                'iterations': iterations,
                'successful_requests': successful_requests,
                'success_rate': (successful_requests / iterations) * 100,
                'avg_response_time_ms': statistics.mean(response_times),
                'min_response_time_ms': min(response_times),
                'max_response_time_ms': max(response_times),
                'median_response_time_ms': statistics.median(response_times),
                'std_dev_ms': statistics.stdev(response_times) if len(response_times) > 1 else 0
            }
        else:
            return {
                'test_type': 'single_translation',
                'error': 'لم تنجح أي طلبات'
            }
    
    def test_concurrent_translation_performance(self, concurrent_users: int = 10, requests_per_user: int = 10) -> Dict[str, Any]:
        """
        اختبار أداء الترجمة المتزامنة
        """
        print(f"اختبار أداء الترجمة المتزامنة ({concurrent_users} مستخدم متزامن، {requests_per_user} طلب لكل مستخدم)...")
        
        def make_requests(user_id: int) -> List[float]:
            """تنفيذ طلبات لمستخدم واحد"""
            user_response_times = []
            
            for i in range(requests_per_user):
                word = self.test_words[(user_id * requests_per_user + i) % len(self.test_words)]
                
                start_time = time.time()
                try:
                    response = requests.post(
                        f"{self.base_url}/translate",
                        json={"text": word},
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        if 'processing_time_ms' in data:
                            user_response_times.append(data['processing_time_ms'])
                        else:
                            user_response_times.append((time.time() - start_time) * 1000)
                            
                except Exception as e:
                    print(f"خطأ للمستخدم {user_id}, الطلب {i+1}: {str(e)}")
            
            return user_response_times
        
        # تنفيذ الطلبات المتزامنة
        start_time = time.time()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = [executor.submit(make_requests, user_id) for user_id in range(concurrent_users)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        total_time = time.time() - start_time
        
        # تجميع النتائج
        all_response_times = []
        total_requests = 0
        
        for user_times in results:
            all_response_times.extend(user_times)
            total_requests += len(user_times)
        
        if all_response_times:
            return {
                'test_type': 'concurrent_translation',
                'concurrent_users': concurrent_users,
                'requests_per_user': requests_per_user,
                'total_requests': total_requests,
                'successful_requests': len(all_response_times),
                'success_rate': (len(all_response_times) / (concurrent_users * requests_per_user)) * 100,
                'total_test_time_seconds': total_time,
                'requests_per_second': len(all_response_times) / total_time,
                'avg_response_time_ms': statistics.mean(all_response_times),
                'min_response_time_ms': min(all_response_times),
                'max_response_time_ms': max(all_response_times),
                'median_response_time_ms': statistics.median(all_response_times),
                'std_dev_ms': statistics.stdev(all_response_times) if len(all_response_times) > 1 else 0
            }
        else:
            return {
                'test_type': 'concurrent_translation',
                'error': 'لم تنجح أي طلبات'
            }
    
    def test_fuzzy_search_performance(self, iterations: int = 50) -> Dict[str, Any]:
        """
        اختبار أداء البحث التقريبي
        """
        print(f"اختبار أداء البحث التقريبي ({iterations} تكرار)...")
        
        # كلمات بأخطاء إملائية للاختبار
        fuzzy_words = [
            "helo", "wrold", "computr", "buk", "watr",
            "hous", "carr", "phon", "tabl", "char"
        ]
        
        response_times = []
        successful_requests = 0
        
        for i in range(iterations):
            word = fuzzy_words[i % len(fuzzy_words)]
            
            start_time = time.time()
            try:
                response = requests.post(
                    f"{self.base_url}/search/fuzzy",
                    json={"word": word, "threshold": 0.6},
                    timeout=5
                )
                
                if response.status_code == 200:
                    successful_requests += 1
                    response_times.append((time.time() - start_time) * 1000)
                else:
                    print(f"خطأ في البحث التقريبي {i+1}: {response.status_code}")
                    
            except Exception as e:
                print(f"خطأ في البحث التقريبي {i+1}: {str(e)}")
        
        if response_times:
            return {
                'test_type': 'fuzzy_search',
                'iterations': iterations,
                'successful_requests': successful_requests,
                'success_rate': (successful_requests / iterations) * 100,
                'avg_response_time_ms': statistics.mean(response_times),
                'min_response_time_ms': min(response_times),
                'max_response_time_ms': max(response_times),
                'median_response_time_ms': statistics.median(response_times),
                'std_dev_ms': statistics.stdev(response_times) if len(response_times) > 1 else 0
            }
        else:
            return {
                'test_type': 'fuzzy_search',
                'error': 'لم تنجح أي طلبات'
            }
    
    def test_cache_performance(self, iterations: int = 100) -> Dict[str, Any]:
        """
        اختبار أداء التخزين المؤقت
        """
        print(f"اختبار أداء التخزين المؤقت ({iterations} تكرار)...")
        
        # استخدام نفس الكلمة لاختبار التخزين المؤقت
        test_word = "hello"
        
        first_request_time = None
        cached_request_times = []
        successful_requests = 0
        
        for i in range(iterations):
            start_time = time.time()
            try:
                response = requests.post(
                    f"{self.base_url}/translate",
                    json={"text": test_word},
                    timeout=5
                )
                
                if response.status_code == 200:
                    successful_requests += 1
                    response_time = (time.time() - start_time) * 1000
                    
                    if i == 0:
                        first_request_time = response_time
                    else:
                        cached_request_times.append(response_time)
                        
                else:
                    print(f"خطأ في اختبار التخزين المؤقت {i+1}: {response.status_code}")
                    
            except Exception as e:
                print(f"خطأ في اختبار التخزين المؤقت {i+1}: {str(e)}")
        
        if cached_request_times and first_request_time:
            avg_cached_time = statistics.mean(cached_request_times)
            cache_improvement = ((first_request_time - avg_cached_time) / first_request_time) * 100
            
            return {
                'test_type': 'cache_performance',
                'iterations': iterations,
                'successful_requests': successful_requests,
                'success_rate': (successful_requests / iterations) * 100,
                'first_request_time_ms': first_request_time,
                'avg_cached_request_time_ms': avg_cached_time,
                'cache_improvement_percentage': cache_improvement,
                'min_cached_time_ms': min(cached_request_times),
                'max_cached_time_ms': max(cached_request_times)
            }
        else:
            return {
                'test_type': 'cache_performance',
                'error': 'لم تنجح أي طلبات'
            }
    
    def run_all_tests(self) -> Dict[str, Any]:
        """
        تشغيل جميع اختبارات الأداء
        """
        print("بدء اختبارات الأداء الشاملة...")
        print("=" * 50)
        
        results = {}
        
        # اختبار الخادم أولاً
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code != 200:
                return {'error': 'الخادم غير متاح'}
        except Exception as e:
            return {'error': f'لا يمكن الوصول للخادم: {str(e)}'}
        
        # تشغيل الاختبارات
        results['single_translation'] = self.test_single_translation_performance()
        print()
        
        results['concurrent_translation'] = self.test_concurrent_translation_performance()
        print()
        
        results['fuzzy_search'] = self.test_fuzzy_search_performance()
        print()
        
        results['cache_performance'] = self.test_cache_performance()
        print()
        
        # الحصول على إحصائيات النظام
        try:
            response = requests.get(f"{self.base_url}/statistics", timeout=5)
            if response.status_code == 200:
                results['system_statistics'] = response.json()['statistics']
        except Exception as e:
            print(f"لا يمكن الحصول على إحصائيات النظام: {str(e)}")
        
        return results
    
    def print_results(self, results: Dict[str, Any]):
        """
        طباعة نتائج الاختبارات بشكل منسق
        """
        print("=" * 60)
        print("نتائج اختبارات الأداء")
        print("=" * 60)
        
        for test_name, test_results in results.items():
            if test_name == 'system_statistics':
                continue
                
            print(f"\n{test_results.get('test_type', test_name).upper()}:")
            print("-" * 40)
            
            if 'error' in test_results:
                print(f"خطأ: {test_results['error']}")
                continue
            
            if 'success_rate' in test_results:
                print(f"معدل النجاح: {test_results['success_rate']:.2f}%")
            
            if 'avg_response_time_ms' in test_results:
                print(f"متوسط وقت الاستجابة: {test_results['avg_response_time_ms']:.2f} مللي ثانية")
                print(f"أسرع استجابة: {test_results['min_response_time_ms']:.2f} مللي ثانية")
                print(f"أبطأ استجابة: {test_results['max_response_time_ms']:.2f} مللي ثانية")
                print(f"الوسيط: {test_results['median_response_time_ms']:.2f} مللي ثانية")
            
            if 'requests_per_second' in test_results:
                print(f"الطلبات في الثانية: {test_results['requests_per_second']:.2f}")
            
            if 'cache_improvement_percentage' in test_results:
                print(f"تحسن التخزين المؤقت: {test_results['cache_improvement_percentage']:.2f}%")
        
        # طباعة إحصائيات النظام
        if 'system_statistics' in results:
            print(f"\nإحصائيات النظام:")
            print("-" * 40)
            
            db_stats = results['system_statistics'].get('database_statistics', {})
            cache_stats = results['system_statistics'].get('cache_statistics', {})
            
            if db_stats:
                print(f"إجمالي عمليات البحث: {db_stats.get('total_searches', 0)}")
                print(f"عمليات البحث الناجحة: {db_stats.get('successful_searches', 0)}")
                print(f"معدل نجاح قاعدة البيانات: {db_stats.get('success_rate', 0):.2f}%")
            
            if cache_stats:
                translation_cache = cache_stats.get('translation_cache', {})
                if translation_cache:
                    print(f"معدل إصابة التخزين المؤقت: {translation_cache.get('hit_rate_percentage', 0):.2f}%")
                    print(f"حجم التخزين المؤقت: {translation_cache.get('size', 0)}")

def main():
    """
    الدالة الرئيسية لتشغيل اختبارات الأداء
    """
    tester = PerformanceTest()
    
    print("اختبار الأداء لنظام الترجمة الإنجليزية-العربية")
    print("=" * 60)
    
    results = tester.run_all_tests()
    
    if 'error' in results:
        print(f"خطأ في الاختبار: {results['error']}")
        return
    
    tester.print_results(results)
    
    # حفظ النتائج في ملف
    with open('performance_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\nتم حفظ النتائج التفصيلية في: performance_results.json")

if __name__ == "__main__":
    main()

