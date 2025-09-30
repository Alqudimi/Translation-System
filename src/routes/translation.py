from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from src.services.translation_engine import translation_engine
from src.services.dictionary_service import DictionaryService
from src.utils.data_importer import DataImporter
import json
import os

translation_bp = Blueprint('translation', __name__)

@translation_bp.route('/translate', methods=['POST'])
@cross_origin()
def translate_text():
    """
    ترجمة النص
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'error': 'يجب تقديم النص المراد ترجمته',
                'success': False
            }), 400
        
        text = data['text'].strip()
        if not text:
            return jsonify({
                'error': 'النص المراد ترجمته فارغ',
                'success': False
            }), 400
        
        source_lang = data.get('source_lang', 'en')
        target_lang = data.get('target_lang', 'ar')
        
        # تنفيذ الترجمة
        result = translation_engine.translate(text, source_lang, target_lang)
        
        return jsonify({
            'success': True,
            'original_text': result.original_text,
            'translated_text': result.translated_text,
            'translation_type': result.translation_type,
            'confidence_score': result.confidence_score,
            'suggestions': result.suggestions,
            'processing_time_ms': result.processing_time_ms,
            'cached': result.cached
        })
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 400
    except Exception as e:
        return jsonify({
            'error': f'خطأ في الخادم: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/dictionary/<word>', methods=['GET'])
@cross_origin()
def get_word_details(word):
    """
    الحصول على تفاصيل كلمة من القاموس
    """
    try:
        entry = DictionaryService.get_exact_translation(word)
        
        if entry:
            return jsonify({
                'success': True,
                'word_details': entry.to_dict()
            })
        else:
            # البحث عن كلمات مشابهة
            suggestions = DictionaryService.search_fuzzy(word, 0.6, 5)
            
            return jsonify({
                'success': False,
                'message': 'الكلمة غير موجودة في القاموس',
                'suggestions': [entry.to_dict() for entry in suggestions]
            }), 404
            
    except Exception as e:
        return jsonify({
            'error': f'خطأ في الخادم: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/dictionary', methods=['POST'])
@cross_origin()
def add_word():
    """
    إضافة كلمة جديدة إلى القاموس
    """
    try:
        data = request.get_json()
        
        required_fields = ['english_word', 'arabic_translation']
        for field in required_fields:
            if not data or field not in data or not data[field].strip():
                return jsonify({
                    'error': f'الحقل المطلوب "{field}" مفقود أو فارغ',
                    'success': False
                }), 400
        
        # إضافة الكلمة
        entry = DictionaryService.add_entry(
            english_word=data['english_word'].strip(),
            arabic_translation=data['arabic_translation'].strip(),
            pronunciation=data.get('pronunciation', '').strip() or None,
            part_of_speech=data.get('part_of_speech', '').strip() or None,
            examples=data.get('examples', [])
        )
        
        return jsonify({
            'success': True,
            'message': 'تم إضافة الكلمة بنجاح',
            'word_details': entry.to_dict()
        }), 201
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 400
    except Exception as e:
        return jsonify({
            'error': f'خطأ في الخادم: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/search/prefix/<prefix>', methods=['GET'])
@cross_origin()
def search_by_prefix(prefix):
    """
    البحث عن الكلمات التي تبدأ بالبادئة المحددة
    """
    try:
        limit = request.args.get('limit', 10, type=int)
        limit = min(max(limit, 1), 50)  # تحديد الحد الأدنى والأقصى
        
        results = translation_engine.search_by_prefix(prefix, limit)
        
        return jsonify({
            'success': True,
            'prefix': prefix,
            'results': results,
            'count': len(results)
        })
        
    except Exception as e:
        return jsonify({
            'error': f'خطأ في الخادم: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/search/fuzzy', methods=['POST'])
@cross_origin()
def fuzzy_search():
    """
    البحث التقريبي عن الكلمات
    """
    try:
        data = request.get_json()
        
        if not data or 'word' not in data:
            return jsonify({
                'error': 'يجب تقديم الكلمة المراد البحث عنها',
                'success': False
            }), 400
        
        word = data['word'].strip()
        threshold = data.get('threshold', 0.6)
        limit = data.get('limit', 5)
        
        # التحقق من صحة المعاملات
        threshold = max(0.1, min(threshold, 1.0))
        limit = min(max(limit, 1), 20)
        
        results = DictionaryService.search_fuzzy(word, threshold, limit)
        
        return jsonify({
            'success': True,
            'search_word': word,
            'threshold': threshold,
            'results': [entry.to_dict() for entry in results],
            'count': len(results)
        })
        
    except Exception as e:
        return jsonify({
            'error': f'خطأ في الخادم: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/popular', methods=['GET'])
@cross_origin()
def get_popular_words():
    """
    الحصول على الكلمات الأكثر شيوعاً
    """
    try:
        limit = request.args.get('limit', 50, type=int)
        limit = min(max(limit, 1), 100)
        
        popular_words = translation_engine.get_popular_translations(limit)
        
        return jsonify({
            'success': True,
            'popular_words': popular_words,
            'count': len(popular_words)
        })
        
    except Exception as e:
        return jsonify({
            'error': f'خطأ في الخادم: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/statistics', methods=['GET'])
@cross_origin()
def get_statistics():
    """
    الحصول على إحصائيات النظام
    """
    try:
        stats = translation_engine.get_engine_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
        
    except Exception as e:
        return jsonify({
            'error': f'خطأ في الخادم: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/import', methods=['POST'])
@cross_origin()
def import_dictionary_data():
    """
    استيراد بيانات القاموس من ملف
    """
    try:
        if 'file' not in request.files:
            return jsonify({
                'error': 'لم يتم تحديد ملف للاستيراد',
                'success': False
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'error': 'لم يتم اختيار ملف',
                'success': False
            }), 400
        
        # حفظ الملف مؤقتاً
        temp_filename = f"temp_import_{file.filename}"
        temp_path = os.path.join('/tmp', temp_filename)
        file.save(temp_path)
        
        try:
            # تحديد نوع الملف والاستيراد
            if file.filename.endswith('.json'):
                imported_count = DataImporter.import_from_json(temp_path)
            elif file.filename.endswith('.csv'):
                imported_count = DataImporter.import_from_csv(temp_path)
            else:
                return jsonify({
                    'error': 'نوع الملف غير مدعوم. يرجى استخدام JSON أو CSV',
                    'success': False
                }), 400
            
            return jsonify({
                'success': True,
                'message': f'تم استيراد {imported_count} إدخال بنجاح',
                'imported_count': imported_count
            })
            
        finally:
            # حذف الملف المؤقت
            if os.path.exists(temp_path):
                os.remove(temp_path)
        
    except Exception as e:
        return jsonify({
            'error': f'خطأ في استيراد البيانات: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/validate-import', methods=['POST'])
@cross_origin()
def validate_import_file():
    """
    التحقق من صحة ملف الاستيراد قبل المعالجة
    """
    try:
        if 'file' not in request.files:
            return jsonify({
                'error': 'لم يتم تحديد ملف للتحقق',
                'success': False
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'error': 'لم يتم اختيار ملف',
                'success': False
            }), 400
        
        # حفظ الملف مؤقتاً
        temp_filename = f"temp_validate_{file.filename}"
        temp_path = os.path.join('/tmp', temp_filename)
        file.save(temp_path)
        
        try:
            # تحديد نوع الملف والتحقق
            if file.filename.endswith('.json'):
                validation_result = DataImporter.validate_data_format(temp_path, 'json')
            elif file.filename.endswith('.csv'):
                validation_result = DataImporter.validate_data_format(temp_path, 'csv')
            else:
                return jsonify({
                    'error': 'نوع الملف غير مدعوم. يرجى استخدام JSON أو CSV',
                    'success': False
                }), 400
            
            return jsonify({
                'success': True,
                'validation_result': validation_result
            })
            
        finally:
            # حذف الملف المؤقت
            if os.path.exists(temp_path):
                os.remove(temp_path)
        
    except Exception as e:
        return jsonify({
            'error': f'خطأ في التحقق من الملف: {str(e)}',
            'success': False
        }), 500

@translation_bp.route('/health', methods=['GET'])
@cross_origin()
def health_check():
    """
    فحص صحة الخدمة
    """
    try:
        # اختبار بسيط للترجمة
        test_result = translation_engine.translate("hello", "en", "ar")
        
        return jsonify({
            'success': True,
            'status': 'healthy',
            'message': 'خدمة الترجمة تعمل بشكل طبيعي',
            'test_translation': {
                'input': 'hello',
                'output': test_result.translated_text,
                'type': test_result.translation_type
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'unhealthy',
            'error': str(e)
        }), 500

