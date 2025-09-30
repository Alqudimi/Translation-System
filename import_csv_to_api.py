import csv
import requests
import json
import time

API_BASE_URL = "http://localhost:5000/api"
CSV_FILE_PATH = "/home/ubuntu/upload/engAraDictionary.csv"

def import_dictionary_from_csv(csv_file_path: str):
    """يقرأ ملف CSV ويقوم بإرسال الكلمات ومعانيها إلى API المترجم."""
    print(f"بدء استيراد البيانات من: {csv_file_path}")
    
    successful_imports = 0
    failed_imports = 0
    
    with open(csv_file_path, mode="r", encoding="utf-8") as file:
        reader = csv.reader(file)
        # تخطي الصف الأول إذا كان يحتوي على رؤوس الأعمدة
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
            
            data = {
                "english_word": english_word,
                "arabic_translation": arabic_translation,
                "pronunciation": "", 
                "part_of_speech": "", 
                "examples": [] 
            }
            
            try:
                response = requests.post(f"{API_BASE_URL}/dictionary", json=data)
                response.raise_for_status() 
                print(f"تم استيراد الكلمة بنجاح: {english_word} -> {arabic_translation}")
                successful_imports += 1
            except requests.exceptions.RequestException as e:
                print(f"فشل استيراد الكلمة {english_word} (الصف {i+1}): {e}")
                if response is not None:
                    print(f"استجابة الخادم: {response.status_code} - {response.text}")
                failed_imports += 1
            
            time.sleep(0.01) 
            
    print("\nعملية الاستيراد اكتملت.")
    print(f"عدد الكلمات التي تم استيرادها بنجاح: {successful_imports}")
    print(f"عدد الكلمات التي فشل استيرادها: {failed_imports}")

if __name__ == "__main__":
    import_dictionary_from_csv(CSV_FILE_PATH)


