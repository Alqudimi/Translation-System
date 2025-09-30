import csv
import json
from sqlalchemy.exc import IntegrityError
from src.models.dictionary import db, DictionaryEntry
from src.main import app

def bulk_import_from_csv(csv_file_path: str, batch_size: int = 1000):
    """يقرأ ملف CSV ويقوم بإدخال الكلمات ومعانيها مباشرة إلى قاعدة البيانات بكميات كبيرة."""
    print(f"بدء الاستيراد المجمع من: {csv_file_path}")
    
    successful_imports = 0
    failed_imports = 0
    entries_to_add = []
    
    with app.app_context():
        with open(csv_file_path, mode="r", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader, None) # تخطي رأس الملف
            
            for i, row in enumerate(reader):
                if not row:
                    continue
                
                english_word = row[0].strip()
                arabic_translation = row[1].strip() if len(row) > 1 else ""
                
                if not english_word or not arabic_translation:
                    print(f"تجاهل الصف {i+1} بسبب عدم وجود كلمة إنجليزية أو ترجمة عربية: {row}")
                    failed_imports += 1
                    continue
                
                entry = DictionaryEntry(
                    english_word=english_word.lower(),
                    arabic_translation=arabic_translation,
                    pronunciation="", 
                    part_of_speech="", 
                    examples=json.dumps([])
                )
                entries_to_add.append(entry)
                
                if len(entries_to_add) >= batch_size:
                    try:
                        db.session.bulk_save_objects(entries_to_add)
                        db.session.commit()
                        successful_imports += len(entries_to_add)
                        print(f"تم استيراد {len(entries_to_add)} إدخال بنجاح. الإجمالي: {successful_imports}")
                        entries_to_add = []
                    except IntegrityError:
                        db.session.rollback()
                        print(f"خطأ في التكامل عند استيراد دفعة. محاولة الإدخال الفردي.")
                        for single_entry in entries_to_add:
                            try:
                                db.session.add(single_entry)
                                db.session.commit()
                                successful_imports += 1
                            except IntegrityError:
                                db.session.rollback()
                                failed_imports += 1
                                print(f"فشل استيراد الكلمة المكررة: {single_entry.english_word}")
                            except Exception as e:
                                db.session.rollback()
                                failed_imports += 1
                                print(f"فشل استيراد الكلمة {single_entry.english_word}: {e}")
                        entries_to_add = []
                    except Exception as e:
                        db.session.rollback()
                        failed_imports += len(entries_to_add)
                        print(f"فشل استيراد دفعة من الصف {i+1}: {e}")
                        entries_to_add = []
            
            # معالجة أي إدخالات متبقية
            if entries_to_add:
                try:
                    db.session.bulk_save_objects(entries_to_add)
                    db.session.commit()
                    successful_imports += len(entries_to_add)
                    print(f"تم استيراد {len(entries_to_add)} إدخال بنجاح. الإجمالي: {successful_imports}")
                except IntegrityError:
                    db.session.rollback()
                    print(f"خطأ في التكامل عند استيراد دفعة أخيرة. محاولة الإدخال الفردي.")
                    for single_entry in entries_to_add:
                        try:
                            db.session.add(single_entry)
                            db.session.commit()
                            successful_imports += 1
                        except IntegrityError:
                            db.session.rollback()
                            failed_imports += 1
                            print(f"فشل استيراد الكلمة المكررة: {single_entry.english_word}")
                        except Exception as e:
                            db.session.rollback()
                            failed_imports += 1
                            print(f"فشل استيراد الكلمة {single_entry.english_word}: {e}")
                except Exception as e:
                    db.session.rollback()
                    failed_imports += len(entries_to_add)
                    print(f"فشل استيراد الدفعة الأخيرة: {e}")

    print("\nعملية الاستيراد المجمع اكتملت.")
    print(f"عدد الكلمات التي تم استيرادها بنجاح: {successful_imports}")
    print(f"عدد الكلمات التي فشل استيرادها: {failed_imports}")
    return successful_imports, failed_imports

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("الاستخدام: python bulk_importer.py <csv_file_path>")
        sys.exit(1)
    
    csv_path = sys.argv[1]
    
    # تأكد من تهيئة قاعدة البيانات قبل التشغيل
    with app.app_context():
        db.create_all()
        print("تم التأكد من تهيئة قاعدة البيانات.")
    
    successful, failed = bulk_import_from_csv(csv_path)
    print(f"\nالنتائج النهائية: تم استيراد {successful} بنجاح، فشل {failed}.")


