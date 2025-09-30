import pandas as pd
from tqdm.auto import tqdm
from src.models.dictionary import db, DictionaryEntry
from src.main import app  # استبدل بالمسار الصحيح لملف Flask app

CSV_PATH = '/storage/emulated/0/Projects/Service/engAraDictionary.csv'
BATCH_SIZE = 10000  # حجم الدفعة الكبير لتسريع العملية

def load_csv(path):
    """قراءة ملف CSV وتنظيفه"""
    print("📖 قراءة ملف CSV...")
    df = pd.read_csv(path)
    
    # تحقق من الأعمدة
    if 'english' not in df.columns or 'arabic' not in df.columns:
        raise ValueError("CSV يجب أن يحتوي على عمودين 'english' و 'arabic'")
    
    # إزالة الصفوف الفارغة
    df = df.dropna(subset=['english', 'arabic']).copy()
    
    # تنظيف الفراغات
    df['english'] = df['english'].str.strip()
    df['arabic'] = df['arabic'].str.strip()
    
    # إزالة أي تكرارات داخل CSV نفسه
    df = df.drop_duplicates(subset=['english'])
    
    return df

def insert_entries(df):
    """إدخال البيانات بسرعة وأمان"""
    total_added = 0

    with app.app_context():
        # جلب كل الكلمات الموجودة مسبقًا في مجموعة للتأكد من عدم التكرار
        existing_words = set(word[0] for word in db.session.query(DictionaryEntry.english_word).all())
        entries_batch = []

        print("🔄 معالجة البيانات وإدخالها في قاعدة البيانات...")
        for _, row in tqdm(df.iterrows(), total=len(df), desc="معالجة الكلمات"):
            eng = row['english']
            ara = row['arabic']

            # تخطي الكلمات الموجودة مسبقًا
            if eng in existing_words:
                continue

            entries_batch.append(DictionaryEntry(
                english_word=eng,
                arabic_translation=ara
            ))

            # إضافة الدفعة عند الوصول إلى الحجم المحدد
            if len(entries_batch) >= BATCH_SIZE:
                db.session.bulk_save_objects(entries_batch)
                db.session.commit()
                total_added += len(entries_batch)
                # إضافة الكلمات الجديدة إلى existing_words لتجنب التكرار
                existing_words.update([e.english_word for e in entries_batch])
                entries_batch = []

        # إدخال أي دفعة متبقية
        if entries_batch:
            db.session.bulk_save_objects(entries_batch)
            db.session.commit()
            total_added += len(entries_batch)

    print(f"✅ تم إضافة {total_added} كلمة جديدة إلى قاعدة البيانات!")

if __name__ == "__main__":
    df = load_csv(CSV_PATH)
    insert_entries(df)
