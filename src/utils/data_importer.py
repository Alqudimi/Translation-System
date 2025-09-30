import json
import csv
import os
import sys
from typing import List, Dict, Any, Generator
from src.services.dictionary_service import DictionaryService

class DataImporter:
    """
    أداة لاستيراد البيانات الضخمة للقاموس من مصادر مختلفة
    """
    
    @staticmethod
    def import_from_json(file_path: str, batch_size: int = 1000) -> int:
        """
        استيراد البيانات من ملف JSON
        
        تنسيق الملف المتوقع:
        [
            {
                "english_word": "hello",
                "arabic_translation": "مرحبا",
                "pronunciation": "həˈloʊ",
                "part_of_speech": "interjection",
                "examples": ["Hello, how are you?", "Say hello to your friend"]
            },
            ...
        ]
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"الملف غير موجود: {file_path}")
        
        total_imported = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
                if not isinstance(data, list):
                    raise ValueError("يجب أن يكون ملف JSON عبارة عن قائمة من الكائنات")
                
                # معالجة البيانات على دفعات
                for i in range(0, len(data), batch_size):
                    batch = data[i:i + batch_size]
                    imported_count = DictionaryService.bulk_import(batch)
                    total_imported += imported_count
                    
                    print(f"تم استيراد {imported_count} إدخال من الدفعة {i//batch_size + 1}")
                
        except json.JSONDecodeError as e:
            raise ValueError(f"خطأ في تحليل ملف JSON: {str(e)}")
        except Exception as e:
            raise Exception(f"خطأ في استيراد البيانات: {str(e)}")
        
        return total_imported
    
    @staticmethod
    def import_from_csv(file_path: str, batch_size: int = 1000, 
                       column_mapping: Dict[str, str] = None) -> int:
        """
        استيراد البيانات من ملف CSV
        
        Args:
            file_path: مسار ملف CSV
            batch_size: حجم الدفعة للاستيراد
            column_mapping: خريطة أعمدة CSV إلى حقول قاعدة البيانات
                           مثال: {'English': 'english_word', 'Arabic': 'arabic_translation'}
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"الملف غير موجود: {file_path}")
        
        # الخريطة الافتراضية للأعمدة
        if column_mapping is None:
            column_mapping = {
                'english_word': 'english_word',
                'arabic_translation': 'arabic_translation',
                'pronunciation': 'pronunciation',
                'part_of_speech': 'part_of_speech',
                'examples': 'examples'
            }
        
        total_imported = 0
        batch = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for row in reader:
                    # تحويل الصف حسب خريطة الأعمدة
                    entry = {}
                    for csv_col, db_field in column_mapping.items():
                        if csv_col in row and row[csv_col]:
                            if db_field == 'examples' and row[csv_col]:
                                # تحويل الأمثلة من نص مفصول بفواصل إلى قائمة
                                entry[db_field] = [ex.strip() for ex in row[csv_col].split(';') if ex.strip()]
                            else:
                                entry[db_field] = row[csv_col].strip()
                    
                    # التأكد من وجود الحقول المطلوبة
                    if 'english_word' in entry and 'arabic_translation' in entry:
                        batch.append(entry)
                    
                    # معالجة الدفعة عند الوصول للحجم المحدد
                    if len(batch) >= batch_size:
                        imported_count = DictionaryService.bulk_import(batch)
                        total_imported += imported_count
                        print(f"تم استيراد {imported_count} إدخال من دفعة بحجم {len(batch)}")
                        batch = []
                
                # معالجة الدفعة الأخيرة
                if batch:
                    imported_count = DictionaryService.bulk_import(batch)
                    total_imported += imported_count
                    print(f"تم استيراد {imported_count} إدخال من الدفعة الأخيرة")
                
        except Exception as e:
            raise Exception(f"خطأ في استيراد البيانات من CSV: {str(e)}")
        
        return total_imported
    
    @staticmethod
    def import_from_text_pairs(file_path: str, separator: str = '\t', batch_size: int = 1000) -> int:
        """
        استيراد البيانات من ملف نصي يحتوي على أزواج الكلمات
        
        تنسيق الملف:
        hello\tمرحبا
        world\tعالم
        ...
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"الملف غير موجود: {file_path}")
        
        total_imported = 0
        batch = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):  # تجاهل الأسطر الفارغة والتعليقات
                        continue
                    
                    parts = line.split(separator)
                    if len(parts) >= 2:
                        english_word = parts[0].strip()
                        arabic_translation = parts[1].strip()
                        
                        if english_word and arabic_translation:
                            entry = {
                                'english_word': english_word,
                                'arabic_translation': arabic_translation
                            }
                            
                            # إضافة حقول إضافية إذا كانت موجودة
                            if len(parts) > 2 and parts[2].strip():
                                entry['pronunciation'] = parts[2].strip()
                            if len(parts) > 3 and parts[3].strip():
                                entry['part_of_speech'] = parts[3].strip()
                            
                            batch.append(entry)
                    else:
                        print(f"تحذير: تجاهل السطر {line_num} - تنسيق غير صحيح: {line}")
                    
                    # معالجة الدفعة عند الوصول للحجم المحدد
                    if len(batch) >= batch_size:
                        imported_count = DictionaryService.bulk_import(batch)
                        total_imported += imported_count
                        print(f"تم استيراد {imported_count} إدخال من دفعة بحجم {len(batch)}")
                        batch = []
                
                # معالجة الدفعة الأخيرة
                if batch:
                    imported_count = DictionaryService.bulk_import(batch)
                    total_imported += imported_count
                    print(f"تم استيراد {imported_count} إدخال من الدفعة الأخيرة")
                
        except Exception as e:
            raise Exception(f"خطأ في استيراد البيانات من الملف النصي: {str(e)}")
        
        return total_imported
    
    @staticmethod
    def create_sample_data(output_file: str = 'sample_dictionary.json', size: int = 100) -> str:
        """
        إنشاء بيانات عينة للاختبار
        """
        sample_data = [
            {
                "english_word": "hello",
                "arabic_translation": "مرحبا",
                "pronunciation": "həˈloʊ",
                "part_of_speech": "interjection",
                "examples": ["Hello, how are you?", "Say hello to your friend"]
            },
            {
                "english_word": "world",
                "arabic_translation": "عالم",
                "pronunciation": "wɜːrld",
                "part_of_speech": "noun",
                "examples": ["The world is beautiful", "Welcome to our world"]
            },
            {
                "english_word": "computer",
                "arabic_translation": "حاسوب",
                "pronunciation": "kəmˈpjuːtər",
                "part_of_speech": "noun",
                "examples": ["I use my computer daily", "The computer is fast"]
            },
            {
                "english_word": "book",
                "arabic_translation": "كتاب",
                "pronunciation": "bʊk",
                "part_of_speech": "noun",
                "examples": ["I read a good book", "This book is interesting"]
            },
            {
                "english_word": "water",
                "arabic_translation": "ماء",
                "pronunciation": "ˈwɔːtər",
                "part_of_speech": "noun",
                "examples": ["Drink more water", "Water is essential for life"]
            }
        ]
        
        # تكرار البيانات للوصول للحجم المطلوب
        extended_data = []
        for i in range(size):
            base_entry = sample_data[i % len(sample_data)].copy()
            if i >= len(sample_data):
                # إضافة رقم للكلمات المكررة
                base_entry['english_word'] += f"_{i}"
            extended_data.append(base_entry)
        
        with open(output_file, 'w', encoding='utf-8') as file:
            json.dump(extended_data, file, ensure_ascii=False, indent=2)
        
        return output_file
    
    @staticmethod
    def validate_data_format(file_path: str, file_type: str = 'json') -> Dict[str, Any]:
        """
        التحقق من صحة تنسيق البيانات قبل الاستيراد
        """
        if not os.path.exists(file_path):
            return {'valid': False, 'error': f'الملف غير موجود: {file_path}'}
        
        try:
            if file_type.lower() == 'json':
                with open(file_path, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    
                    if not isinstance(data, list):
                        return {'valid': False, 'error': 'يجب أن يكون ملف JSON عبارة عن قائمة'}
                    
                    # التحقق من عينة من البيانات
                    sample_size = min(10, len(data))
                    required_fields = ['english_word', 'arabic_translation']
                    
                    for i, entry in enumerate(data[:sample_size]):
                        if not isinstance(entry, dict):
                            return {'valid': False, 'error': f'الإدخال {i} ليس كائن صحيح'}
                        
                        for field in required_fields:
                            if field not in entry or not entry[field]:
                                return {'valid': False, 'error': f'الحقل المطلوب "{field}" مفقود في الإدخال {i}'}
                    
                    return {
                        'valid': True,
                        'total_entries': len(data),
                        'sample_entry': data[0] if data else None
                    }
            
            elif file_type.lower() == 'csv':
                with open(file_path, 'r', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    headers = reader.fieldnames
                    
                    if not headers:
                        return {'valid': False, 'error': 'ملف CSV فارغ أو لا يحتوي على رؤوس أعمدة'}
                    
                    # قراءة عينة من البيانات
                    sample_rows = []
                    for i, row in enumerate(reader):
                        sample_rows.append(row)
                        if i >= 5:  # قراءة أول 5 صفوف فقط
                            break
                    
                    return {
                        'valid': True,
                        'headers': headers,
                        'sample_rows': sample_rows,
                        'total_rows': 'غير محدد (يتطلب قراءة كامل الملف)'
                    }
            
            else:
                return {'valid': False, 'error': f'نوع الملف غير مدعوم: {file_type}'}
                
        except Exception as e:
            return {'valid': False, 'error': f'خطأ في قراءة الملف: {str(e)}'}

def main():
    """
    دالة رئيسية لاختبار أدوات الاستيراد
    """
    if len(sys.argv) < 2:
        print("الاستخدام: python data_importer.py <command> [args]")
        print("الأوامر المتاحة:")
        print("  create_sample <output_file> <size>")
        print("  import_json <file_path>")
        print("  import_csv <file_path>")
        print("  validate <file_path> <file_type>")
        return
    
    command = sys.argv[1]
    
    try:
        if command == 'create_sample':
            output_file = sys.argv[2] if len(sys.argv) > 2 else 'sample_dictionary.json'
            size = int(sys.argv[3]) if len(sys.argv) > 3 else 100
            
            created_file = DataImporter.create_sample_data(output_file, size)
            print(f"تم إنشاء ملف البيانات العينة: {created_file}")
            
        elif command == 'import_json':
            if len(sys.argv) < 3:
                print("يرجى تحديد مسار ملف JSON")
                return
            
            file_path = sys.argv[2]
            imported_count = DataImporter.import_from_json(file_path)
            print(f"تم استيراد {imported_count} إدخال بنجاح من {file_path}")
            
        elif command == 'import_csv':
            if len(sys.argv) < 3:
                print("يرجى تحديد مسار ملف CSV")
                return
            
            file_path = sys.argv[2]
            imported_count = DataImporter.import_from_csv(file_path)
            print(f"تم استيراد {imported_count} إدخال بنجاح من {file_path}")
            
        elif command == 'validate':
            if len(sys.argv) < 4:
                print("يرجى تحديد مسار الملف ونوعه")
                return
            
            file_path = sys.argv[2]
            file_type = sys.argv[3]
            result = DataImporter.validate_data_format(file_path, file_type)
            
            if result['valid']:
                print("✓ الملف صحيح ومناسب للاستيراد")
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print("✗ الملف غير صحيح:")
                print(result['error'])
        
        else:
            print(f"أمر غير معروف: {command}")
            
    except Exception as e:
        print(f"خطأ: {str(e)}")

if __name__ == '__main__':
    main()

